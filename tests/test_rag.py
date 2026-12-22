from core.rag_pipeline import answer_question
from core.vector_store import VectorStore

def test_empty_store_returns_no_context_message():
    answer, sources = answer_question(VectorStore(), "What is this paper about?")
    assert "could not find relevant text" in answer.lower()
    assert sources == []
