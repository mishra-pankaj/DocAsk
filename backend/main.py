import shutil
import tempfile
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from answer import answer_question
from db import get_connection
from ingest_service import DuplicateDocumentError, ingest_pdf

app = FastAPI(title="Document QA")

# Allow the React dev server (Vite default port) to call the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class AskRequest(BaseModel):
    document_id: int
    question: str


@app.post("/documents", status_code=201)
async def upload_document(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are accepted.")

    # Save the upload to a temp file, since PyMuPDF and the hash need a path
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        shutil.copyfileobj(file.file, tmp)
        tmp_path = tmp.name

    try:
        doc_id = ingest_pdf(tmp_path, filename=file.filename)
    except DuplicateDocumentError as e:
        raise HTTPException(status_code=409, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {e}")
    finally:
        Path(tmp_path).unlink(missing_ok=True)

    return {"document_id": doc_id, "filename": file.filename, "status": "ready"}


@app.get("/documents")
def list_documents():
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT id, filename, page_count, status, created_at "
            "FROM documents ORDER BY created_at DESC"
        ).fetchall()
    return [
        {
            "id": r[0],
            "filename": r[1],
            "page_count": r[2],
            "status": r[3],
            "created_at": r[4].isoformat(),
        }
        for r in rows
    ]


@app.post("/ask")
def ask(req: AskRequest):
    with get_connection() as conn:
        exists = conn.execute(
            "SELECT status FROM documents WHERE id = %s", (req.document_id,)
        ).fetchone()
    if not exists:
        raise HTTPException(status_code=404, detail="Document not found.")
    if exists[0] != "ready":
        raise HTTPException(status_code=409, detail="Document is not ready yet.")

    result = answer_question(req.document_id, req.question)
    return result