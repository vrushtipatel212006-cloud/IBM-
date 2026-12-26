# AI Resume Analyzer and Job Recommendation System

A beginner-friendly academic GenAI project built with Python and Streamlit.

## Features
- Upload a text-based PDF resume.
- Extract selectable PDF text using PyMuPDF.
- Detect skills using a transparent keyword dictionary.
- Estimate experience when a simple experience phrase is present.
- Compare detected skills against a sample CSV job dataset.
- Recommend the top matching roles and list matched/missing skills.
- Generate improvement feedback with Gemini when an API key is configured.
- Run without an API key using clearly labelled rule-based demo feedback.

## Setup (Windows PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

If PowerShell blocks activation, use Command Prompt:

```cmd
.venv\Scripts\activate.bat
pip install -r requirements.txt
streamlit run app.py
```

## Optional Gemini setup
1. Copy `.env.example` and rename the copy to `.env`.
2. Add your own Gemini API key after `GEMINI_API_KEY=`.
3. Restart Streamlit.

Never upload `.env` or share your API key publicly. The application works without Gemini, but feedback will be rule-based rather than generated.

## Dataset
`dataset/jobs.csv` is a small illustrative dataset created for this academic demonstration. It is not a live vacancy feed.

## Limitations
- Currently supports text-based PDFs. Scanned image-only PDFs need OCR.
- Skill detection is keyword-based and can miss synonyms or context.
- Experience extraction uses simple text patterns and may be inaccurate.
- Match percentage is an educational skill-overlap estimate, not an official ATS score.
- Recommendations are based only on the sample dataset and are not hiring decisions.
- Do not use this prototype to make employment decisions.

## Submission
Include source files, `dataset/jobs.csv`, `requirements.txt`, screenshots of the running app, and the project report PDF in the public GitHub repository. Do not upload resumes, `.env`, or personal API keys.
