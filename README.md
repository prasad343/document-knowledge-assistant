# V4 — AI, ML and RAG workspace

**Start here:** `START_WINDOWS.bat` (no key), or `START_RAG_WINDOWS.bat` (advanced semantic stack + optional Gemini). See the V4 section below for details.

## V3 visual redesign

Warm ivory and violet knowledge studio with editorial typography and separate evidence pane. V3 presentation, data and core ML models are retained; V4 upgrades the assistant API.

# V2 — Full-stack intelligence workspace

Double-click `START_WINDOWS.bat`, open http://127.0.0.1:8000, select **Create account**, enter a demo email and password (8+ characters). SQLite stores salted password hashes, session records and account activity. All `/api/` endpoints except login/register require authentication. Each project has its own database and accounts. Never commit the database or API keys.

## Workspace features

- Separate views for overview, data, prediction/question tool, analysis, evaluation, reports and API documentation.
- Account-specific activity history with CSV export and browser Print / Save PDF. SQLite persists activity across restarts; document uploads are account-scoped and stored locally.
- Optional Gemini generation: set `GEMINI_API_KEY` before starting. Local mode is evidence retrieval and extractive answering, not a generative LLM. External Gemini calls are unverified and send context to Google.
- Local demo auth only: no email verification, password reset, rate limits, TLS or production hardening. Do not publicly expose as-is. Synthetic/fictional data only; no real-world performance claim.
- Run `python -m pytest -q` in the project virtual environment. REST API documentation at `/docs`; log in through the app first so the browser has a session cookie.

---

# Document Knowledge Assistant

A local-first enterprise document Q&A prototype: upload text PDFs, TXT or Markdown, split into source-linked chunks, retrieve passages, preview extractive summaries, and optionally generate answers using Gemini with citation IDs. Default TF-IDF lexical retrieval requires no API key. Optional Sentence Transformers embeddings use LangChain FAISS for normalized-vector semantic retrieval. Source IDs do not guarantee factual correctness.

**Data:** three original fictional workplace policies bundled for demonstrations. Evaluation uses six hand-written questions; no external benchmark claim.

```mermaid
flowchart LR
 A[PDF TXT MD] --> B[Text extraction]
 B --> C[Source linked chunks]
 C --> D[TF-IDF or embeddings]
 D --> E[Similarity retrieval]
 E --> F[Extractive answer]
 E --> G[Optional Gemini generation]
 F --> H[Cited web UI]
 G --> H
```

## Optional AI modes (not needed for local demo)

Install `pip install -r requirements-semantic.txt` and set `SEMANTIC_SEARCH=1` before starting for sentence-transformer retrieval. Model download requires internet. For Gemini set `GEMINI_API_KEY` in your environment and optionally `GEMINI_MODEL` (default `gemini-2.5-flash`). Provider access and model availability are your responsibility. In Windows PowerShell use `$env:GEMINI_API_KEY="your-key"`; never commit the key. Select Gemini mode in the interface. It sends retrieved excerpts to an external service. Live Gemini and semantic-model download were not verified in the offline build environment.

## API and evaluation

- GET `/api/documents`: library and retrieval mode
- POST `/api/upload`: multipart file
- POST `/api/ask`: `{"question":"How many paid annual leave days?","use_llm":false}`
- GET `/api/summary?name=employee_handbook.txt`: extractive preview
- DELETE `/api/documents`: reset uploaded data
- `python evaluate.py`: regenerate retrieval evaluation

## Limitations

Per-account uploads persist in SQLite; the search index is rebuilt in memory. No OCR, encrypted PDF handling guarantees, or persistent vector database. Retrieval threshold is heuristic. Local answers quote passages rather than generate novel text. Prompt injection and hallucinations remain possible in external generation mode; use only non-sensitive demo content. No document classification model is included.


## Quick start (Windows PowerShell or CMD)

Requires Python 3.11 or 3.12. From this repository folder:

```bat
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000 for the UI or http://127.0.0.1:8000/docs for interactive API documentation. Stop with Ctrl+C. On macOS/Linux use `python3 -m venv .venv` and `.venv/bin/python` instead.

## Testing and container

```bat
.venv\Scripts\python.exe -m pytest -q
docker build -t portfolio-app .
docker run --rm -p 8000:8000 portfolio-app
```

Docker requires Docker Desktop/Engine. GitHub Actions runs pytest on push and pull request. The application is a portfolio prototype, not a hardened production deployment. Do not expose it publicly without access control, monitoring and security review.

## Repository layout

- `app.py`: FastAPI routes and frontend hosting
- `static/`: responsive dashboard and browser client
- `data/`: labeled demonstration data
- `artifacts/metrics.json`: measured local evaluation
- `notebooks/`: reproducible analysis walkthrough
- `tests/`: automated unit and API smoke tests
- `.github/workflows/ci.yml`: automated test workflow

## Browser preview

Run locally and open the address above. Browser navigation was blocked in the build environment, so screenshots and end-to-end browser verification are not included. API tests passed.

## Notebook setup

Install Jupyter separately with `pip install notebook` and run `jupyter notebook` from the repository root.

## V3 interface preview

![Static overview preview using application HTML/CSS and sample data](UI_PREVIEW.png)

This is a static browser render, not live browser end-to-end verification.


## V4 — evidence-grounded RAG upgrade

The V3 interface and ML features are preserved. All assistants now retrieve relevant passages, return source IDs and excerpts, and abstain when no evidence is found. The default `START_WINDOWS.bat` runs TF-IDF extractive search without API keys. `START_RAG_WINDOWS.bat` installs the advanced optional stack, downloads the public Hugging Face MiniLM embedding model, builds a LangChain FAISS index, and prompts for an optional Gemini key (not saved to disk). With a key, select Gemini RAG in the assistant; without it, the advanced mode uses semantic retrieval and extractive answers, not LLM generation. Indexes are built in memory, not loaded from untrusted serialized files.

Gemini receives your question and selected excerpts; use demo/non-sensitive data only. Citation ID checks do not prove factual accuracy. Invalid citations fall back to retrieved text. The domain policies and investigations are fictional, and the original ML datasets remain synthetic. No live bank/retailer integration.

Run `python evaluate_rag.py` to regenerate offline evaluation, or `python evaluate_rag.py --semantic` after installing advanced dependencies. Add `--llm` with `GEMINI_API_KEY` set to evaluate live generation using exact phrase matches, citation validity, and cited evidence matches (heuristics, not human-reviewed factuality). Explicitly opted-in live evaluation sends fictional benchmark excerpts to Gemini. The committed `artifacts/rag_evaluation.json` is the local TF-IDF result, not the advanced or live score.

V4 verification: see TEST_REPORT.txt. Advanced third-party packages and live Gemini were unavailable in the build environment; these execution paths require local validation. UI_PREVIEW.png is the earlier V3 layout preview, not a V4 browser screenshot.

```mermaid
flowchart LR
 Q[Question] --> R[TF-IDF or LangChain FAISS + MiniLM]
 K[Domain knowledge and account-scoped evidence] --> R
 R --> E[Top evidence with source IDs]
 E --> X[Local extractive answer]
 E --> G[Optional Gemini LLM]
 G --> C[Citation ID validation]
 C --> U[Cited answer or extractive fallback]
 X --> U
```
