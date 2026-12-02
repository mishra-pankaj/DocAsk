import fitz  # PyMuPDF


def extract_pages(pdf_path: str) -> list[dict]:
    """Return a list of {page_number, text} dicts, one per page."""
    pages = []
    with fitz.open(pdf_path) as doc:
        for index, page in enumerate(doc):
            text = page.get_text("text")
            pages.append({"page_number": index + 1, "text": text})
    return pages


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> list[dict]:
    """Split text into overlapping chunks. Offsets refer to the cleaned text."""
    text = " ".join(text.split())  # collapse whitespace, matches cleaned offsets
    if not text:
        return []

    chunks = []
    start = 0
    step = chunk_size - overlap
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunks.append({"text": text[start:end], "char_start": start, "char_end": end})
        if end == len(text):
            break
        start += step
    return chunks


def build_chunks(pdf_path: str, chunk_size: int = 500, overlap: int = 50) -> list[dict]:
    """Return a flat list of chunks with document-wide chunk_index and char offsets."""
    results = []
    chunk_index = 0  # unique across the whole document, not per page
    for page in extract_pages(pdf_path):
        for c in chunk_text(page["text"], chunk_size, overlap):
            results.append({
                "page_number": page["page_number"],
                "chunk_index": chunk_index,
                "text": c["text"],
                "char_start": c["char_start"],
                "char_end": c["char_end"],
            })
            chunk_index += 1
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