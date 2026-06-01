import json
from retriever import Retriever

retriever = Retriever()

TOOLS = [
    {
        "name": "search_documents",
        "description": "Hujjatlardan savol bo'yicha eng tegishli bo'laklarni qidiradi",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Qidiruv so'rovi"
                },
                "k": {
                    "type": "integer",
                    "description": "Nechta natija qaytarilsin (default: 5)"
                }
            },
            "required": ["query"]
        }
    },{
        "name": "get_chunk_neighbors",
        "description": "Berilgan chunk_id atrofidagi qo'shni bo'laklarni qaytaradi, qo'shimcha kontekst olish uchun",
        "input_schema": {
            "type": "object",
            "properties": {
                "chunk_id": {
                    "type": "string",
                    "description": "Bo'lak ID si"
                }
            },
            "required": ["chunk_id"]
        }
    },{
        "name": "filter_by_source",
        "description": "Faqat muayyan PDF fayldan qidiradi",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Qidiruv so'rovi"
                },
                "source": {
                    "type": "string",
                    "description": "PDF fayl nomi, masalan: Business.pdf"
                },
                "k": {
                    "type": "integer",
                    "description": "Nechta natija qaytarilsin (default: 5)"
                }
            },
            "required": ["query", "source"]
        }
    }
]

def search_documents(query: str, k: int = 5) -> str:
    results = retriever.search(query, k)
    if not results:
        return "Hech narsa topilmadi."
    output = []
    for i, chunk in enumerate(results):
        output.append(f"[{i+1}] Manba: {chunk['source']}, Sahifa: {chunk['page']}\n{chunk['text']}")
    return "\n\n".join(output)

def get_chunk_neighbors(chunk_id: str) -> str:
    parts = chunk_id.split("_s")
    if len(parts) != 2:
        return "Noto'g'ri chunk_id formati."
    prefix = parts[0]
    start = int(parts[1])
    neighbors = []
    for offset in [-500, 0, 500]:
        neighbor_id_start = max(0, start + offset)
        neighbor_id = f"{prefix}_s{neighbor_id_start}"
        results = retriever.collection.get(ids=[neighbor_id])
        if results["documents"]:
            neighbors.append(f"[chunk_id: {neighbor_id}]\n{results['documents'][0]}")
    if not neighbors:
        return "Qo'shni bo'laklar topilmadi."
    return "\n\n".join(neighbors)

def filter_by_source(query: str, source: str, k: int = 5) -> str:
    results = retriever.collection.query(
        query_embeddings=[retriever.model.encode(query).tolist()],
        n_results=k,
        where={"source": source}
    )
    if not results["documents"][0]:
        return f"{source} faylida hech narsa topilmadi."
    output = []
    for i, doc in enumerate(results["documents"][0]):
        meta = results["metadatas"][0][i]
        output.append(f"[{i+1}] Manba: {meta['source']}, Sahifa: {meta['page']}\n{doc}")
    return "\n\n".join(output)