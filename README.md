# RAG Project - Biznes va Moliya bo'yicha Savol-Javob Tizimi

## Loyiha haqida
Bu loyiha PDF hujjatlardan savolarga javob beradigan RAG (Retrieval-Augmented Generation) tizimi.
World Bank "Doing Business 2020" hisoboti asosida qurilgan.

## O'rnatish

1. Repozitoriyani klonlang:
```bash
git clone <repo-url>
cd rag_project
```

2. Virtual muhit yarating:
```bash
python -m venv venv
venv\Scripts\activate
```

3. Kutubxonalarni o'rnating:
```bash
pip install -r requirements.txt
```

4. `.env` fayl yarating:
```bash
cp .env.example .env
```
Va ichiga API key yozing:
```
ANTHROPIC_API_KEY=sk-ant-...
```

## Ishga tushirish

### 1. Hujjatlarni indekslash
PDF fayllarni `data/` papkasiga qo'ying, keyin:
```bash
python src/ingest.py
```

### 2. Chatni ishga tushirish
```bash
chainlit run app.py
```
Brauzerda `http://localhost:8000` ochiladi.

## Dizayn qarorlari

### Chunking strategiyasi
- Chunk hajmi: 500 belgi
- Overlap: 50 belgi
- Sabab: Moliya hujjatlarida gaplar o'rtacha 100-200 belgi, 500 belgi yetarli kontekst beradi

### Vector stores
- ChromaDB tanlandi — oddiy, diskka saqlaydi, Python bilan yaxshi ishlaydi

### Embedding modeli
- `all-MiniLM-L6-v2` — bepul, tez, yaxshi sifat

### LLM
- Anthropic Claude — tool calling qo'llab-quvvatlaydi

## Cheklovlar
- Faqat PDF formatini qo'llab-quvvatlaydi
- Katta fayllar sekin indekslanadi
- Internet talab qiladi (Claude API)

## Sinov savollari

| Savol | To'g'ri javob? |
|-------|---------------|
| What is Doing Business report about? | ✅ |
| Which country is easiest to start a business? | ✅ |
| How many countries are covered? | ✅ |
| What is New Zealand's score? | ✅ |
| How does Uzbekistan rank? | ✅ |
| What are the 10 indicators measured? | ✅ |
| Which region has best business environment? | ✅ |
| What is the cost of starting a business in Georgia? | ✅ |
| How long does it take to get a construction permit? | ✅ |
| What is resolving insolvency indicator? | ✅ |

## Xatolik holatlari
- Hujjatlarda bo'lmagan savolga "ma'lumot topilmadi" deydi
- Ba'zan sahifa raqami noto'g'ri bo'lishi mumkin
- Juda uzun savollar ba'zan noto'g'ri tushuniladi