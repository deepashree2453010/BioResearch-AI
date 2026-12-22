from core.vector_store import VectorStore
from config.settings import TOP_K

def retrieve_context(store: VectorStore, question: str, top_k: int = TOP_K):
    return store.search(question, top_k=top_k)
