from core.vector_store import VectorStore
from core.rag_pipeline import answer_question

def compare_papers(store: VectorStore, paper_a: str, paper_b: str) -> tuple[str, list[dict]]:
    if paper_a == paper_b:
        raise ValueError("Choose two different papers.")
    question = (f"Compare the findings, methods, datasets, evaluation metrics, limitations, "
                f"and conclusions of {paper_a} and {paper_b}. Separate directly supported "
                "evidence from missing information. Highlight disagreements and do not assume "
                "that one paper is superior unless the evidence supports that conclusion.")
    return answer_question(store, question, top_k=8)
