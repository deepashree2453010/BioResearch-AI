# BioResearch AI — Scientific Research Assistant

A Streamlit RAG application for asking questions about uploaded scientific PDFs, inspecting retrieved passages with page numbers, comparing two papers, and submitting answer feedback.

## Features
- PDF validation (extension, signature, size, encryption, page count)
- PyMuPDF extraction with page metadata
- Overlapping text chunks and local Sentence Transformers embeddings
- In-memory FAISS semantic retrieval
- OpenRouter-compatible LLM answer generation
- Source labels containing filename and page number
- Two-paper comparison, session-scoped history, and feedback

## Requirements
- Python 3.10 or 3.11 recommended
- Internet access for first-time model download and OpenRouter calls
- An OpenRouter API key (free model availability is subject to provider limits)

## Run locally (Windows PowerShell)
```powershell
cd BioResearch-AI
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```
Edit `.env` and set `OPENROUTER_API_KEY`. Then:
```powershell
streamlit run app.py
```
Open the local URL printed by Streamlit.

## Deploy free on Streamlit Community Cloud
1. Create a GitHub repository and push this project. Do not commit `.env`, API keys, PDFs, database files, or private research data.
2. Open https://share.streamlit.io/ and sign in with GitHub.
3. Select **Create app**, choose the repository, branch, and `app.py` as the main file.
4. In the app's **Advanced settings → Secrets**, add:
```toml
OPENROUTER_API_KEY = "your_real_key"
OPENROUTER_MODEL = "openrouter/free"
MAX_UPLOAD_MB = "10"
MAX_PDF_PAGES = "150"
CHUNK_SIZE = "900"
CHUNK_OVERLAP = "150"
TOP_K = "5"
```
5. Deploy. Check the app logs if dependency installation or model download fails.

The included `config/settings.py` already reads Streamlit Cloud secrets, so no additional code change is required.

## Security and privacy limitations
- The FAISS index and uploaded PDF bytes are held in Streamlit session memory; clearing papers or ending/restarting the app removes the active index.
- SQLite history is session-ID scoped, but this starter does not implement user authentication. It is not a secure multi-user SaaS deployment.
- Streamlit Community Cloud local disk is ephemeral. Do not use it as the only store for important data.
- PDF text is untrusted input. The LLM prompt instructs the model not to follow document instructions, but prompt-injection defenses are not perfect.
- The application does not perform OCR on scanned PDFs.
- Similarity scores are retrieval scores, not scientific confidence or truth scores.
- Avoid uploading confidential, unpublished, identifiable, or restricted documents to a third-party LLM. Retrieved passages are sent to the configured provider.
- This is research support, not medical diagnosis or treatment advice.

## Run tests
```powershell
pytest -q
```

## Troubleshooting
- **No text extracted:** PDF may be scanned; OCR is not included.
- **OpenRouter 401:** check the key in `.env` / Streamlit Secrets.
- **429 / model unavailable:** wait, choose another currently available free model slug, or check OpenRouter model limits.
- **First run is slow:** Sentence Transformers downloads the embedding model once and may need several hundred MB of memory/disk.
- **Cloud build fails:** check Python/runtime compatibility and Streamlit app logs. If memory is insufficient, use a smaller embedding model or an external embedding service.

## Suggested next production upgrades
Authentication, durable object storage, per-user vector indexes, background ingestion, OCR, malware scanning, audit logs, deletion workflows, evaluation dataset, and stronger prompt-injection controls.
