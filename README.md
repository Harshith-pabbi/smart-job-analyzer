# Smart Job Analyzer

A Streamlit application for extracting structured insights from job descriptions and comparing resumes against a role. Resume analysis includes a transparent, rule-based estimated ATS compatibility score; optional Groq-powered extraction is separate and can be disabled by leaving the API key unset.

The score is an estimate for resume improvement, not an official ATS score and not a hiring decision.

## Features

- Extract job title, experience level, required/preferred skills, fit score, and resume tips.
- Compare resume skills and keywords with a pasted job description.
- Show an ATS estimate with five weighted components:
  - Resume parsing quality: 15%
  - Keyword relevance: 30%
  - Skills relevance: 25%
  - Resume structure: 15%
  - Experience relevance: 15%
- Parse text-based PDF and DOCX resumes in memory (5 MB upload limit).
- Use rule-based matching without requiring a paid API or API key.
- Export the structured job-analysis result as JSON.

## Requirements

- Python 3.10 or later
- Dependencies listed in `requirements.txt`
- Optional: a Groq API key for AI-generated job-description extraction

## Local installation

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` and set `GROQ_API_KEY` only if you want to enable optional Groq analysis. Never commit `.env`; it is excluded by `.gitignore`.

### macOS/Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

## Environment variables

| Variable | Required | Purpose |
|---|---|---|
| `GROQ_API_KEY` | No | Enables optional Groq-based job-description extraction. ATS scoring and rule-based matching work without it. |

Set secrets through your process environment or deployment provider's secret/environment-variable settings. Do not put real credentials in source code, README files, screenshots, or `.env.example`.

## Run and test

Start the app:

```bash
python -m streamlit run app.py
```

Run the ATS and file-validation tests:

```bash
python -m unittest test_ats.py
```

The legacy `test_analyzer.py` and key setup/diagnostic scripts may call external Groq APIs; do not run them unless you intend to use the configured key and quota.

## Deployment

### Render

1. Push the approved source files to a GitHub repository.
2. Create a Render Web Service connected to that repository.
3. Use `pip install -r requirements.txt` as the build command.
4. Use this start command:

   ```text
   python -m streamlit run app.py --server.address 0.0.0.0 --server.port $PORT
   ```

5. Add `GROQ_API_KEY` as a Render environment variable only if you want optional AI extraction.

Free-tier availability, usage limits, and sleeping behavior are controlled by the hosting provider and may change. The app does not save uploaded resumes to persistent storage. Scanned/image-only PDFs are not OCR-processed.

### Streamlit Community Cloud

Deploy `app.py` from a GitHub repository. If enabling the optional Groq feature, add `GROQ_API_KEY` in the app's Secrets settings. Do not add a real key to the repository.

## Privacy and limitations

Uploaded resume files are parsed in memory and are not intentionally written to disk. Text is used for the current analysis; optional Groq requests send the entered job description and resume text to Groq for processing. Review that provider's terms before enabling the AI option. Keyword matching uses a finite rule-based skills list and may miss synonyms or context.
