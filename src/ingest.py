import os
from dotenv import load_dotenv
from pathlib import Path
import pypdf
from sentence_transformers import SentenceTransformer
import chromadb

load_dotenv()
DATA_DIR = Path("data")
INDEX_DIR = Path("index")
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50
MODEL_NAME = "all-MiniLM-L6-v2"

def load_pdfs(data_dir: Path) -> list[dict]:
    documents = []
    for pdf_file in data_dir.glob("*.pdf"):
        reader = pypdf.PdfReader(pdf_file)
        for page_num, page in enumerate(reader.pages):
            text = page.extract_text()
            if text and text.strip():
                documents.append({
                    "text": text.strip(),
                    "source": pdf_file.name,
                    "page": page_num + 1
                })
    return documents

def chunk_text(text: str, source: str, page: int) -> list[dict]:
    chunks = []
    start = 0
    while start < len(text):
        end = start + CHUNK_SIZE
        chunk = text[start:end]
        chunks.append({
            "text": chunk,
            "source": source,
            "page": page,
            "chunk_id": f"{source}_p{page}_s{start}"
        })
        start = end - CHUNK_OVERLAP

    return chunks

def build_index(chunks: list[dict]) -> None:
    model = SentenceTransformer(MODEL_NAME)
    client = chromadb.PersistentClient(path=str(INDEX_DIR))
    collection = client.get_or_create_collection("documents")
    texts = [chunk["text"] for chunk in chunks]
    ids = [chunk["chunk_id"] for chunk in chunks]
    metadatas = [{"source": chunk["source"], "page": chunk["page"]} for chunk in chunks]
    print("Vektorlar yaratilmoqda...")
    embeddings = model.encode(texts, show_progress_bar=True)
    collection.add(
        documents=texts,
        embeddings=embeddings.tolist(),
        ids=ids,
        metadatas=metadatas
    )
    print("Index saqlandi!")

if __name__ == "__main__":
    print("PDF fayllar o'qilmoqda...")
    documents = load_pdfs(DATA_DIR)
    print(f"{len(documents)} ta sahifa topildi")
    all_chunks = []
    for doc in documents:
        chunks = chunk_text(doc["text"], doc["source"], doc["page"])
        all_chunks.extend(chunks)
    print(f"{len(all_chunks)} ta chunk yaratildi")
    build_index(all_chunks)
    print("Hammasi tayyor!")