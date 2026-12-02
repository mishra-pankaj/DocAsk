from langchain_core.prompts import PromptTemplate
from langchain_ollama import ChatOllama

from search import search_chunks

MODEL_NAME = "gemma3:1b"  # change here to switch models later
NOT_FOUND = "Not found in this document."

PROMPT = PromptTemplate.from_template(
    """You are a question answering assistant.
Answer the question using ONLY the passages below.
If the passages do not contain the answer, reply exactly: {not_found}
Answer in one or two short sentences.

Passages:
{passages}

Question: {question}
Answer:"""
)

llm = ChatOllama(model=MODEL_NAME, temperature=0, num_predict=120)

# The chain: prompt -> model -> plain string
chain = PROMPT | llm | (lambda msg: msg.content)


def format_passages(chunks: list[dict]) -> str:
    return "\n\n".join(f"[page {c['page_number']}] {c['text']}" for c in chunks)


def generate_answer(question: str, chunks: list[dict]) -> str:
    """Ask the local LLM for a short answer grounded in the given chunks."""
    answer = chain.invoke({
        "not_found": NOT_FOUND,
        "passages": format_passages(chunks),
        "question": question,
    })
    return answer.strip()


def answer_question(document_id: int, question: str) -> dict:
    """Retrieve relevant chunks, then generate an answer. Returns answer plus sources."""
    chunks = search_chunks(document_id, question)
    if not chunks:
        return {"answer": NOT_FOUND, "sources": []}

    return {"answer": generate_answer(question, chunks), "sources": chunks}


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 3:
        print("Usage: python backend/answer.py <document_id> <question>")
        sys.exit(1)

    doc_id = int(sys.argv[1])
    question = " ".join(sys.argv[2:])
    result = answer_question(doc_id, question)

    print("Answer:", result["answer"])
    for s in result["sources"]:
        print(f"  source: page {s['page_number']}, similarity {s['similarity']:.3f}")