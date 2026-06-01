from pathlib import Path
from sentence_transformers import SentenceTransformer
import chromadb

INDEX_DIR = Path("index")
MODEL_NAME = "all-MiniLM-L6-v2"

class Retriever:
    def __init__(self):
        self.model = SentenceTransformer(MODEL_NAME)
        self.client = chromadb.PersistentClient(path=str(INDEX_DIR))
        self.collection = self.client.get_collection("documents")

    def search(self, query: str, k: int = 5) -> list[dict]:
        query_embedding = self.model.encode(query).tolist()
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=k
        )
        chunks = []
        for i, doc in enumerate(results["documents"][0]):
            chunks.append({
                "text": doc,
                "source": results["metadatas"][0][i]["source"],
                "page": results["metadatas"][0][i]["page"],
                "chunk_id": results["ids"][0][i]
            })
        return chunks