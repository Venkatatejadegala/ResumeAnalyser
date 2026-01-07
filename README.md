# AI Career Scout - Resume Analyzer

An intelligent resume analysis tool that uses AI to provide career insights, skill analysis, and job recommendations based on your resume.

## Features

- **Resume Analysis**: Upload your resume (PDF) and get instant feedback
- **Career Insights**: Receive a detailed analysis of your profile strength
- **Skill Identification**: Discover your top skills and tools
- **Job Recommendations**: Get personalized job role suggestions
- **Modern UI**: Clean, responsive interface with smooth animations
- **Secure**: File processing happens locally, with secure API calls

## Prerequisites

- Python 3.8+
- Node.js (for frontend assets if needed)
- Google Gemini API key

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/resume-analyzer.git
   cd resume-analyzer
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: .\venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Set up environment variables:
   Create a `.env` file in the root directory and add your Gemini API key:
   ```
   GEMINI_API_KEY=your_api_key_here
   FLASK_SECRET_KEY=your_secret_key_here
   FLASK_DEBUG=True
   ```

## Running the Application

1. Start the Flask development server:
   ```bash
   python app.py
   ```

2. Open your browser and navigate to:
   ```
   http://localhost:8080
   ```

## Project Structure

```
resume-analyzer/
├── app.py                # Main Flask application
├── requirements.txt       # Python dependencies
├── .env                  # Environment variables
├── .gitignore            # Git ignore file
├── README.md             # This file
├── uploads/              # Temporary storage for uploaded files
│   └── .gitkeep          # Keep the directory in git
└── templates/
    └── index.html        # Frontend interface
```

## API Endpoints

- `GET /`: Serve the main application interface
- `POST /analyze`: Process and analyze the uploaded resume

## Error Handling

The application includes comprehensive error handling for:
- File upload errors
- Invalid file types
- API rate limiting
- Server-side processing errors

## Security Considerations

- File uploads are validated for type and size
- Sensitive data is stored in environment variables
- Rate limiting is implemented to prevent abuse
- Uploaded files are automatically deleted after processing

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- Built with [Flask](https://flask.palletsprojects.com/)
- Powered by [Google's Gemini AI](https://ai.google/)
- Styled with [Tailwind CSS](https://tailwindcss.com/)
- Icons by [Feather Icons](https://feathericons.com/)
