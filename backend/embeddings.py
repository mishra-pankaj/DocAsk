from sentence_transformers import SentenceTransformer

MODEL_NAME = "Qwen/Qwen3-Embedding-0.6B"
EXPECTED_DIM = 1024

# Qwen3-Embedding recommends this prefix for queries (not for documents)
QUERY_TASK = "Given a question, retrieve the passages that answer it"

_model = None


def get_model() -> SentenceTransformer:
    """Load the model once and reuse it for every call."""
    global _model
    if _model is None:
        _model = SentenceTransformer(MODEL_NAME)
    return _model


def embed_documents(texts: list[str]) -> list[list[float]]:
    """Embed document chunks. No instruction prefix."""
    vectors = get_model().encode(
        texts,
        batch_size=16,
        normalize_embeddings=True,
        show_progress_bar=False,
    )
    return vectors.tolist()


def embed_query(question: str) -> list[float]:
    """Embed a user question with the query instruction prefix."""
    text = f"Instruct: {QUERY_TASK}\nQuery:{question}"
    vector = get_model().encode(text, normalize_embeddings=True)
    return vector.tolist()


if __name__ == "__main__":
    doc_vecs = embed_documents(["Delhi is the capital of India."])
    query_vec = embed_query("What is the capital of India?")
    print("Model dimension:", len(doc_vecs[0]))
    assert len(doc_vecs[0]) == EXPECTED_DIM, "Dimension mismatch with schema"
    assert len(query_vec) == EXPECTED_DIM
    print("Embeddings OK")