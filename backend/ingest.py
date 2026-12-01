import fitz  # PyMuPDF


def extract_pages(pdf_path: str) -> list[dict]:
    """Return a list of {page_number, text} dicts, one per page."""
    pages = []
    with fitz.open(pdf_path) as doc:
        for index, page in enumerate(doc):
            text = page.get_text("text")
            pages.append({"page_number": index + 1, "text": text})
    return pages


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> list[str]:
    """Split text into overlapping character-based chunks."""
    text = " ".join(text.split())  # collapse newlines and extra spaces
    if not text:
        return []

    chunks = []
    start = 0
    step = chunk_size - overlap
    while start < len(text):
        chunks.append(text[start:start + chunk_size])
        start += step
    return chunks


def build_chunks(pdf_path: str, chunk_size: int = 500, overlap: int = 50) -> list[dict]:
    """Return a flat list of chunks, each tagged with its page number."""
    results = []
    for page in extract_pages(pdf_path):
        for chunk_index, chunk in enumerate(
            chunk_text(page["text"], chunk_size, overlap)
        ):
            results.append({
                "page_number": page["page_number"],
                "chunk_index": chunk_index,
                "text": chunk,
            })
    return results


if __name__ == "__main__":
    import sys

    if len(sys.argv) != 2:
        print("Usage: python ingest.py path/to/file.pdf")
        sys.exit(1)

    chunks = build_chunks(sys.argv[1])
    print(f"Total chunks: {len(chunks)}\n")
    for c in chunks:
        print(f"--- page {c['page_number']} | chunk {c['chunk_index']} ---")
        print(c["text"])
        print()