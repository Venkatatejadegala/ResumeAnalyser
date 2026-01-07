import os
import time
import logging
import hashlib
import json
from pathlib import Path

# Flask & Utils
from flask import Flask, request, jsonify, render_template
from werkzeug.utils import secure_filename
import PyPDF2
from cachetools import TTLCache
from dotenv import load_dotenv

# Gemini SDK
import google.generativeai as genai

# ------------------ SETUP ------------------

load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY", "") 
genai.configure(api_key=API_KEY)

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # 5MB

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parent
UPLOAD_FOLDER = BASE_DIR / "uploads"
UPLOAD_FOLDER.mkdir(exist_ok=True)

analysis_cache = TTLCache(maxsize=100, ttl=3600)

# ------------------ ROUTES ------------------

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/analyze", methods=["POST"])
def analyze():
    if "resume" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files["resume"]
    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400

    file_path = None

    try:
        filename = secure_filename(file.filename)
        file_path = UPLOAD_FOLDER / f"{int(time.time())}_{filename}"
        file.save(file_path)

        text = ""
        try:
            with open(file_path, "rb") as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    text += (page.extract_text() or "") + "\n"
        except Exception as pdf_err:
            return jsonify({"error": "Failed to read PDF content"}), 400

        resume_text = text.strip()
        if not resume_text:
            return jsonify({"error": "PDF is empty or unreadable"}), 400

        cache_key = hashlib.md5(resume_text.encode()).hexdigest()
        if cache_key in analysis_cache:
            return jsonify(analysis_cache[cache_key])

        model = genai.GenerativeModel("gemini-2.5-flash")

        # High-Authority Surgical Prompt
        prompt = f"""
You are a Senior Executive Recruiter and a lead Architect of modern Applicant Tracking Systems (ATS). 
Perform a deep, surgical, and authentic analysis of the provided resume. 

CRITICAL INSTRUCTION: 
- DO NOT use generic advice (e.g., "Use more numbers" or "Check grammar"). 
- YOU MUST reference actual text found in the resume for every "issue" identified.
- YOU MUST provide a professional, ready-to-use "fix" that is customized to the candidate's specific experience.
- If the resume is already high-quality, find advanced optimizations (e.g., switching from passive to active voice in a specific bullet point).

FOCUS AREAS:
1. Quantifiable Achievements: Identify specific bullet points where a metric is missing and suggest a way to estimate it based on the context.
2. Action Verbs: Find weak or repetitive verbs (e.g., "Led", "Responsible for") and provide high-impact alternatives.
3. ATS Logic: Check for formatting that breaks parsers (columns, headers, or graphics) and identify missing industry-standard keywords.

RESUME TEXT:
{resume_text[:15000]}

Return ONLY a valid JSON object with this structure:
{{
  "candidate_summary": "A high-level, recruiter-style 2-sentence pitch.",
  "top_skills": ["List only high-impact hard/soft skills found in the text"],
  "tools_and_tech": ["List specific software, frameworks, or languages identified"],
  "profile_strength": number (0-100),
  "pro_strengths": ["Identify 3-5 unique selling points or excellent structural wins found in this specific document"],
  "critical_fixes": {{
    "Grammar & Language": [{{ "issue": "Quote the specific weak phrase or grammatical error from the resume", "fix": "Provide the exact professional re-written version" }}],
    "Structure & Flow": [{{ "issue": "Specific structural flaw found (e.g., 'The Skills section is placed after Experience, which buries your tech stack')", "fix": "Specific layout correction" }}],
    "ATS & Formatting": [{{ "issue": "Identify the exact keyword missing for their target field or the exact formatting element that will break a parser", "fix": "Specific action to take" }}]
  }},
  "recommended_roles": [
    {{ "title": "string", "why": "Strategic reasoning based on their actual experience", "match_percentage": number }}
  ]
}}
"""

        response = model.generate_content(
            prompt,
            generation_config=genai.types.GenerationConfig(
                response_mime_type="application/json"
            )
        )

        if not response.text:
            return jsonify({"error": "AI failed to generate a response"}), 500

        result = json.loads(response.text)
        result["profile_strength"] = max(0, min(100, int(result.get("profile_strength", 50))))

        analysis_cache[cache_key] = result
        return jsonify(result)

    except Exception as e:
        logger.error(f"Analysis error: {e}", exc_info=True)
        return jsonify({"error": "Surgical analysis failed"}), 500

    finally:
        if file_path and file_path.exists():
            try:
                file_path.unlink()
            except:
                pass

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080, debug=True)