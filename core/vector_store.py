import faiss
import numpy as np
from core.text_chunker import TextChunk
from core.embedding_engine import embed_texts

class VectorStore:
    """In-memory FAISS index. Keep one instance per Streamlit session."""
    def __init__(self):
        self.index = None
        self.chunks: list[TextChunk] = []

    def add_chunks(self, chunks: list[TextChunk]) -> None:
        if not chunks:
            return
        vectors = embed_texts([c.text for c in chunks])
        if self.index is None:
            self.index = faiss.IndexFlatIP(vectors.shape[1])
        elif self.index.d != vectors.shape[1]:
            raise ValueError("Embedding dimension mismatch.")
        self.index.add(vectors)
        self.chunks.extend(chunks)

    def search(self, query: str, top_k: int = 5) -> list[tuple[TextChunk, float]]:
        if self.index is None or not self.chunks:
            return []
        vector = embed_texts([query])
        scores, indices = self.index.search(vector, min(top_k, len(self.chunks)))
        hits = []
        for score, idx in zip(scores[0], indices[0]):
            if idx >= 0:
                hits.append((self.chunks[int(idx)], float(score)))
        return hits
