# System Design

## Arxitektura diagrammasi

```mermaid
graph TD
    A[Foydalanuvchi] -->|Savol| B[Chainlit UI]
    B --> C[Agent - Claude]
    C -->|search_documents| D[Tools]
    C -->|get_chunk_neighbors| D
    C -->|filter_by_source| D
    D --> E[Retriever]
    E -->|query embedding| F[SentenceTransformer]
    F --> E
    E -->|top-k search| G[ChromaDB]
    G --> E
    E --> D
    D --> C
    C -->|Javob + manba| B
    B -->|Ko'rsatish| A

    H[PDF fayllar] -->|ingest.py| I[Text chunks]
    I -->|SentenceTransformer| J[Vektorlar]
    J -->|ChromaDB| G
```

## Ma'lumot oqimi

1. Foydalanuvchi savol yozadi
2. Chainlit `run_agent` ga uzatadi
3. Claude savolni tahlil qilsadi
4. Claude `search_documents` toolini chaqiradi
5. Retriever savolni vektorga aylantiradi
6. ChromaDB dan top-5 bo'lak topiladi
7. Bo'laklar Claude ga qaytariladi
8. Claude javob tuzadi, manba ko'rsatadi
9. Javob Chainlit orqali ko'rsatiladi

## Trade-off muhokamasi

### Chunking strategiyasi
- 500 belgi — kichik bo'lsa kontekst yetmaydi, katta bo'lsa noaniq natija
- 50 belgi overlap — gaplar bo'linib ketmasin deb

### Vector store
- ChromaDB — oddiy, bepul, diskka saqlaydi
- FAISS ham bo'lardi, lekin metadata saqlash qiyinroq

### Top-k qiymati
- k=5 — kamroq bo'lsa ma'lumot yetmaydi, ko'proq bo'lsa context window to'lib ketadi

### Narx vs sifat
- `all-MiniLM-L6-v2` — bepul, tez, lekin OpenAI embedding dan zaifroq
- Claude API — har so'rovda ~$0.01-0.05

### Corpus 100x o'ssa nima o'zgaradi?
- ChromaDB o'rniga Qdrant yoki Pinecone ishlatiladi
- Embedding lar batch qilib yaratiladi
- Reranker qo'shiladi (cross-encoder)

## Production tizim uchun 3 ta yaxshilash

1. **Kuzatuv (Observability)** — har so'rov uchun latency, token sarfi, xatolar loglanadi
2. **Baholash (Evaluation)** — LLM-as-judge bilan avtomatik sifat tekshiruvi
3. **Xavfsizlik (Safety)** — PII filtri, access control, rate limiting