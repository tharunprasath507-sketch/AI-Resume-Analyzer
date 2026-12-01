# AI Resume Analyzer backend

## Requirements

Use Python 3.12–3.15. The dependency set was checked for binary-wheel resolution
on the available Python 3.15.2 runtime. Sentence Transformers downloads
`sentence-transformers/all-MiniLM-L6-v2` locally on first analysis; no paid
model API is used.

## Run on Windows PowerShell

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
# Set SECRET_KEY in .env to a long random value before using accounts.
uvicorn app.main:app --reload
```

Open [http://localhost:8000/docs](http://localhost:8000/docs). The health check
is available at [http://localhost:8000/health](http://localhost:8000/health).

The API processes uploaded files in memory and does not keep the original
resume. Authenticated users get analysis summaries in a local SQLite database.
Only PDF and DOCX files up to 5 MB are accepted; scanned image-only PDFs are
not yet supported.
