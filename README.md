# Resume Match Lab

**[Try the public live demo](https://resume-match-lab-vaishali.tautbeetle16384.chatgpt.site)**

The demo is a browser-only React implementation in the `demo/` directory using the same curated skill dictionary and matching approach, with PDF.js for client-side extraction. Resume inputs never need to leave the browser. The original full-stack Django REST API implementation remains in `backend/` and `frontend/`. The live demo does not deploy the Python server.

To develop the browser demo locally: `cd demo && npm ci && npm run dev`. Run its matcher tests with `node --test src/engine.test.js`.

A full-stack resume-to-job description comparison tool for **job seekers**. Upload a text-based PDF or paste resume text, enter a technical job description, and see an explainable keyword comparison. This is a learning/portfolio project, not a candidate-screening system or commercial ATS.

## Features

- Resume paste / PDF upload with validation (5 MB, 20 pages).
- Skill aliases and boundary-aware matching across languages, backend, frontend, infrastructure, AI and engineering practices.
- Technical keyword coverage, matched/missing terms and group-by-group analysis.
- Approximate resume heading and email checklist.
- Actionable, truthful suggestions, sample data and a copyable report.
- Responsive React and Tailwind CSS UI.
- Django REST API, automated tests and CI workflow.
- No external AI calls, paid API keys or persistent resume storage.

## Stack

React 19 · Vite · Tailwind CSS 4 · Python 3.12 · Django 5.2 · Django REST Framework · pypdf

## Run locally

### Backend (terminal 1)

```bash
cd backend
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py runserver 127.0.0.1:8000
```

### Frontend (terminal 2)

```bash
cd frontend
npm ci
npm run dev
```

Open the URL Vite displays (normally http://127.0.0.1:5173). The Vite proxy sends /api calls to the local Django backend. Click **Load sample** then **Analyze resume** for a fictional example.

## Architecture

```mermaid
flowchart LR
  A[React UI: resume + job] -->|JSON or multipart POST| B[Django REST API]
  B --> C{PDF or text?}
  C -->|PDF| D[pypdf extraction]
  C -->|Text| E[Validated text]
  D --> E
  E --> F[Skill lexicon and token matching]
  F --> G[Coverage, groups, checklist, suggestions]
  G -->|JSON| A
```

## API

- GET /api/health/ — returns status.
- POST /api/analyze/ — JSON fields resume and job; or multipart file and job.
- Output: coverage (number/null), required_count, matched, missing, groups, checklist and suggestions.

Example:

```bash
curl -X POST http://127.0.0.1:8000/api/analyze/ \
  -H "Content-Type: application/json" \
  -d '{"resume":"Python Django PostgreSQL","job":"Python Django Docker"}'
```

The coverage is 67%: 2 of 3 detected job-description skills mentioned. Repeated mentions count once; aliases such as React.js and React are normalized. If no supported skill is detected, coverage is null. Matching is rules-based, not an LLM or a trained ML model.

## Testing

```bash
cd backend
python manage.py check
python manage.py test
```

```bash
cd frontend
npm ci
npm run build
```

## Privacy and limitations

Resume text is used in memory for a request and not saved to a database or sent to a model provider. Standard local server logs may record requests, not deliberately log document contents. Scanned PDF images are not OCR'd. The curated skills dictionary is incomplete and can have false positives; the score does not measure expertise, seniority, formatting, ATS compatibility, or eligibility. Use this tool to improve your own resume, never to automatically rank or reject job applicants. Only add skills you actually possess.

This is a local development configuration, not a production deployment. Before public deployment, disable debug mode, set a unique Django secret, allow only intended hosts, add HTTPS, rate limiting and resource limits, and configure a production web server. Do not upload sensitive real resumes to a public instance.

## Interview talking points

1. Why exact token boundaries prevent "Java" from matching "JavaScript".
2. How alias normalization and unique skill counts make coverage explainable.
3. Why validation handles file size, PDF type, page count, and text limits.
4. Why a stateless API works here and when persistent storage would be useful.
5. How you would extend the matcher with semantic embeddings or an opt-in LLM and evaluate precision without inventing resume claims.

Built with AI-assisted development. Review and understand the source, then extend it with your own changes before presenting it as a personal project.
