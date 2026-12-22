from core.retriever import retrieve_context
from core.llm_engine import generate_answer
from core.vector_store import VectorStore
from security.input_validator import validate_question

def answer_question(store: VectorStore, question: str, top_k: int = 5) -> tuple[str, list[dict]]:
    question = validate_question(question)
    hits = retrieve_context(store, question, top_k=top_k)
    if not hits:
        return "I could not find relevant text in the uploaded papers. Try another question or upload a text-based PDF.", []
    source_blocks, sources = [], []
    for i, (chunk, score) in enumerate(hits, start=1):
        label = f"Source {i}: {chunk.document_name}, page {chunk.page_number}"
        source_blocks.append(f"[{label}]\n{chunk.text}")
        sources.append({"label": label, "document_name": chunk.document_name,
                        "page_number": chunk.page_number, "score": score,
                        "chunk_id": chunk.chunk_id, "text": chunk.text})
    context = "\n\n---\n\n".join(source_blocks)
    return generate_answer(context, question), sources
