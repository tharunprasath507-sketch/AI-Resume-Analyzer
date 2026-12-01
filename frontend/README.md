# AI Resume Analyzer frontend

## Requirements

- Node.js 18 or newer
- npm

## Run locally

```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```

Open [http://localhost:5173](http://localhost:5173).

Set `VITE_API_BASE_URL` in a local `.env` file to override the API base URL. The
default is `http://localhost:8000/api/v1`. The analysis, login, registration,
and history screens require the FastAPI backend to be running.

The upload screen accepts PDF and DOCX files up to 5 MB. Analysis results are
rendered from the API response; the frontend does not generate sample scores or
recommendations.
