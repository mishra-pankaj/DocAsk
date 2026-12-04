# Document QA

Ask questions about a digital PDF. The app finds the most relevant passages with embeddings and vector search, then answers with a short local LLM response, showing the source passages and page numbers.

## How it works

1. **Upload:** the PDF is hashed (duplicates are rejected), text is extracted page by page with PyMuPDF, split into overlapping chunks, embedded with `Qwen/Qwen3-Embedding-0.6B`, and stored in PostgreSQL with pgvector.
2. **Ask:** the question is embedded with the same model and matched against the document's chunks by cosine similarity. Chunks below a threshold are dropped.
3. **Answer:** the remaining passages go to `gemma3:1b` running locally in Ollama, through LangChain. The model answers only from those passages. If nothing matches, the app says "Not found in this document."

## Tech stack

- **Backend:** Python, FastAPI, PyMuPDF, sentence-transformers, psycopg, pgvector, LangChain, Ollama
- **Database:** PostgreSQL with the pgvector extension
- **Frontend:** React with Vite

## Project structure

```
document-qa/
  backend/     FastAPI app, ingestion, embeddings, search, answers
  frontend/    React (Vite) UI
```

## Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL with the pgvector extension
- Ollama, with the `gemma3:1b` model
- About 8 GB RAM is enough for the embedding model and the LLM

## Setup

### 1. Database

Create the database and enable pgvector (on macOS with Homebrew: `brew install pgvector`):

```bash
createdb docAsk
psql docAsk -c "CREATE EXTENSION IF NOT EXISTS vector;"
psql docAsk -f backend/schema.sql
```

### 2. LLM

```bash
ollama pull gemma3:1b
```

### 3. Backend

From the project root:

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r backend/requirements.txt
```

Create `backend/.env`:

```
DATABASE_URL=postgresql://localhost/docAsk
```

Run the API:

```bash
uvicorn main:app --reload --app-dir backend
```

The first request downloads the embedding model (about 1.2 GB). API docs are at http://localhost:8000/docs.

### 4. Frontend

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Create `frontend/.env` before running:

```
VITE_API_URL=http://localhost:8000
```

Open http://localhost:5173.

## Usage

1. Upload a digital PDF (scanned PDFs are not supported).
2. Wait for the processing step to finish.
3. Ask a question. The answer appears with the source passages and page numbers.

## Limitations

- Digital PDFs only. Scanned documents need OCR, which is not included.
- Chunking uses fixed character sizes, so tables and multi-column layouts can split awkwardly.
- Answers use a small local model (`gemma3:1b`), so complex questions may be less accurate.
- Single document per question, no chat history, no authentication.

## Evaluation

<!-- Fill in after running backend/evaluate.py -->
Top-3 retrieval hit rate: X/Y questions on `<document name>`.

## Roadmap

- Delete-document endpoint
- HNSW index for larger document collections
- Docker setup for one-command startup
- OCR support for scanned PDFs