import hashlib
from pgvector import Vector
from pathlib import Path

from db import get_connection
from embeddings import embed_documents
from ingest import build_chunks, extract_pages


class DuplicateDocumentError(Exception):
    """Raised when the same PDF has already been ingested."""

    def __init__(self, document_id: int):
        super().__init__(f"Document already exists with id {document_id}")
        self.document_id = document_id


def file_sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def ingest_pdf(pdf_path: str, filename: str | None = None) -> int:
    """Ingest a PDF end to end. Returns the new document id."""
    path = Path(pdf_path)
    filename = filename or path.name
    file_hash = file_sha256(pdf_path)
    pages = extract_pages(pdf_path)
    page_count = len(pages)

    with get_connection() as conn:
    # 1. Duplicate check, retry cleanup, and create the document row
        existing = conn.execute(
            "SELECT id, status FROM documents WHERE file_hash = %s", (file_hash,)
        ).fetchone()
        if existing:
            if existing[1] == "ready":
                raise DuplicateDocumentError(existing[0])
            # A previous attempt failed; remove it so this upload can retry
            conn.execute("DELETE FROM documents WHERE id = %s", (existing[0],))
            conn.commit()

        doc_id = conn.execute(
            """
            INSERT INTO documents (filename, file_hash, page_count, status)
            VALUES (%s, %s, %s, 'processing')
            RETURNING id
            """,
            (filename, file_hash, page_count),
        ).fetchone()[0]
        conn.commit()

    try:
        # 2. Chunk
        chunks = build_chunks(pdf_path)
        if not chunks:
            raise ValueError("No extractable text found in PDF")

        # 3. Embed in one batched call
        vectors = embed_documents([c["text"] for c in chunks])

        # 4. Store all chunks and mark ready, in one transaction
        with get_connection() as conn:
            with conn.transaction():
                with conn.cursor() as cur:
                    cur.executemany(
                        """
                        INSERT INTO chunks
                            (document_id, page_number, chunk_index, text,
                             char_start, char_end, embedding)
                        VALUES (%s, %s, %s, %s, %s, %s, %s)
                        """,
                        [
                            (
                                doc_id,
                                c["page_number"],
                                c["chunk_index"],
                                c["text"],
                                c["char_start"],
                                c["char_end"],
                                Vector(vectors[i]),
                            )
                            for i, c in enumerate(chunks)
                        ],
                    )
            conn.execute(
                "UPDATE documents SET status = 'ready' WHERE id = %s", (doc_id,)
            )
            conn.commit()

        return doc_id

    except Exception:
        # Mark failed so the document isn't stuck in 'processing'
        with get_connection() as conn:
            conn.execute(
                "UPDATE documents SET status = 'failed' WHERE id = %s", (doc_id,)
            )
            conn.commit()
        raise


if __name__ == "__main__":
    import sys

    if len(sys.argv) != 2:
        print("Usage: python backend/ingest_service.py path/to/file.pdf")
        sys.exit(1)

    try:
        doc_id = ingest_pdf(sys.argv[1])
        print(f"Ingested. document_id = {doc_id}")
    except DuplicateDocumentError as e:
        print(f"Skipped: {e}")