from db import get_connection
from embeddings import embed_query
from pgvector import Vector

DEFAULT_TOP_K = 3
DEFAULT_THRESHOLD = 0.45  # tune in M4


def search_chunks(
    document_id: int,
    question: str,
    top_k: int = DEFAULT_TOP_K,
    threshold: float = DEFAULT_THRESHOLD,
) -> list[dict]:
    """Return the top-k chunks from one document that pass the similarity threshold."""
    query_vector = Vector(embed_query(question))

    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT page_number,
                   chunk_index,
                   text,
                   char_start,
                   char_end,
                   1 - (embedding <=> %s) AS similarity
            FROM chunks
            WHERE document_id = %s
            ORDER BY embedding <=> %s
            LIMIT %s
            """,
            (query_vector, document_id, query_vector, top_k),
        ).fetchall()

    results = [
        {
            "page_number": r[0],
            "chunk_index": r[1],
            "text": r[2],
            "char_start": r[3],
            "char_end": r[4],
            "similarity": float(r[5]),
        }
        for r in rows
        if r[5] >= threshold
    ]
    return results


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 3:
        print("Usage: python backend/search.py <document_id> <question>")
        sys.exit(1)

    doc_id = int(sys.argv[1])
    question = " ".join(sys.argv[2:])
    results = search_chunks(doc_id, question)

    if not results:
        print("No chunks passed the threshold.")
    for r in results:
        print(f"--- page {r['page_number']} | chunk {r['chunk_index']} | similarity {r['similarity']:.3f}")
        print(r["text"])
        print()