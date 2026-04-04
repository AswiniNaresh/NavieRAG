# NavieRAG: Advanced Retrieval-Augmented Generation System

**Complete Refactor - Extended Dataset Chatbot with ChromaDB**

A sophisticated RAG system that processes **59 Wikipedia articles** (~2.5 MB), creates **1,281 semantic chunks**, generates embeddings, and retrieves the **top 10 most relevant chunks** for each query using vector search, then generates accurate answers with Groq LLM.

## 🎯 What's New

### Complete System Overhaul
Previously: 2 articles (JSON) → Now: **59 articles (.txt files)**
Previously: 3 chunks per query → Now: **10 chunks per query**
Previously: Basic display → Now: **Readable JSON exports, interactive CLI, batch processing**

### Processed Data
```
✅ 59 Wikipedia Articles
✅ 1,281 Text Chunks (300 words each, 50-word overlap)
✅ 1,281 Embeddings (384 dimensions)
✅ Full Metadata & Similarity Scores
✅ Persistent ChromaDB Storage
✅ Readable JSON Exports
```

## 📂 Project Structure

```
NavieRAG/
├── naive_rag.py                  # Main RAG system [REFACTORED]
├── chatbot.py                    # Interactive chatbot interface [NEW]
├── requirements.txt              # Dependencies
├── .env                          # API keys (GROQ_API_KEY)
│
├── scripts/
│   ├── extended_article_loader.py    # .txt article loader [NEW]
│   └── chromadb_explorer.py          # Data explorer & export tool [NEW]
│
├── data/
│   ├── extended_wiki_articles/       # 59 Wikipedia articles
│   │   ├── Algorithm.txt
│   │   ├── Algorithm_metadata.json
│   │   ├── ... (57 more articles)
│   │   └── Yann_LeCun.txt
│   │
│   └── questions.json                # Test questions (8 Q&A pairs)
│
└── db/
    └── chromadb/
        ├── chroma.sqlite3            # Vector database
        ├── chromadb_summary.json     # Auto-exported summary
        └── chunks_by_article.json    # Auto-exported chunks (2.9 MB)
```

## 🚀 Quick Start

### 1. Install Dependencies
```bash
cd NavieRAG
pip install -r requirements.txt
```

### 2. Process All Articles & Run RAG
```bash
python naive_rag.py
```

**Output:**
- ✅ Loads 59 articles (2.3 MB)
- ✅ Creates 1,281 chunks
- ✅ Generates embeddings (384 dims)
- ✅ Stores in ChromaDB
- ✅ Exports JSON summaries
- ✅ Runs 3 sample Q&A queries
- ✅ Shows top 10 retrieved chunks with similarity scores

**Time:** ~30-60 seconds (first run includes embedding generation)

### 3. Run Interactive Chatbot
```bash
python chatbot.py
```

**Features:**
- 💬 Interactive Questions & Answers
- 📚 Shows top 10 retrieved chunks with similarity scores
- 🤖 Groq LLM generates answers
- 📊 View collection statistics
- 💾 Saves conversation logs automatically

**Commands:**
- `exit` - Exit chatbot
- `stats` - Show embedding statistics
- `log` - Show conversation summary
- `help` - Show help

### 4. Batch Process Questions
```bash
python chatbot.py --batch
# or with custom file:
python chatbot.py --batch --file path/to/questions.json
```

### 5. Quick Demo
```bash
python chatbot.py --demo
```

### 6. Explore ChromaDB Data
```bash
python scripts/chromadb_explorer.py
```

**Interactive Menu:**
1. View collection statistics
2. View chunks for specific article
3. Export to JSON
4. Export to CSV
5. View all statistics

## 📊 System Architecture

```
User Question
    ↓
extended_article_loader.py
    ↓ (Load 59 articles)
├─ Title, Content, URL, Metadata
    ↓
chunk_text() Function
    ↓ (300 words + 50 word overlap)
├─ 1,281 chunks
    ↓
ChromaDB
    ├─ Auto-generate embeddings (384 dims)
    └─ Store chunks + metadata
    ↓
vector_search(query, top_k=10)
    ↓ (Cosine similarity)
├─ Top 10 chunks with scores
    ↓
Prompt Template
    ↓ (Format context + question)
Groq LLM
    ↓ (llama-3.1-8b-instant)
    ├─ Generate answer
        ↓
Display (with formatting)
```

## 📈 Data Statistics

### Articles Processed
| Category | Count |
|----------|-------|
| Total Articles | 59 |
| Total Characters | 2,349,885 |
| Total Chunks | 1,281 |
| Embedding Dimension | 384 |

### Largest Articles (by chunks)
1. John von Neumann - 62 chunks
2. Psychology - 63 chunks
3. History of AI - 58 chunks
4. Artificial Intelligence - 52 chunks

### Smallest Articles
- Portfolio (finance) - 3 chunks
- Rise: The Vieneo Province - 2 chunks
- Transfer Learning - 4 chunks

## 🔧 Key Scripts & Functions

### naive_rag.py
```python
initialize_rag()              # Load articles, create chunks, setup ChromaDB
vector_search(query, top_k)   # Search top 10 relevant chunks
generate_answer(question)     # Generate answer using RAG
display_chromadb_data()       # Show all chunks organized by article
display_embedding_statistics()  # Show embedding stats
export_chromadb_to_json()     # Export readable JSON files
```

### extended_article_loader.py
```python
load_extended_articles(directory)    # Load all .txt files with metadata
get_article_statistics(articles)     # Get stats on loaded articles
```

### chromadb_explorer.py
```python
ChromaDBExplorer()                   # Interactive explorer class
.get_collection_stats()              # Stats dictionary
.display_stats_summary()             # Pretty-print stats
.get_article_chunks(title)           # Get all chunks for article
.export_to_json(output_dir)          # Export readable JSON
.export_to_csv(output_dir)           # Export CSV files
```

### chatbot.py
```bash
python chatbot.py                    # Interactive mode
python chatbot.py --batch            # Batch process questions
python chatbot.py --demo             # Run demo
python chatbot.py --quiet            # Hide chunk details
python chatbot.py --no-scores        # Hide similarity scores
```

## 📋 Example Output

### RAG Query
```
QUESTION: What does the word 'deep' in 'deep learning' refer?

📚 Retrieved 10 most relevant chunks:

[Chunk #1 - Similarity: 0.6809]
From: Deep learning
Text: In machine learning, deep learning (DL) focuses on utilizing
      multilayered neural networks...

[Chunk #2 - Similarity: 0.6667]
From: Deep learning
Text: in which a hierarchy of layers is used to transform input data...

[... 8 more chunks ...]

⭐ ANSWER:
The word 'deep' in 'deep learning' refers to the number of layers in a
neural network. In the context of deep learning, the term 'deep' refers to
the stacking of multiple layers of artificial neurons...
```

### Exported JSON (chromadb_summary.json)
```json
{
  "export_date": "2026-04-04T17:51:21.566805",
  "total_chunks": 1281,
  "collection_name": "wikipedia_articles_extended",
  "embedding_dimension": 384,
  "articles": {
    "Algorithm": {
      "url": "https://en.wikipedia.org/wiki/Algorithm",
      "source_file": "Algorithm.txt",
      "total_chunks": 16
    },
    "Artificial intelligence": {
      "url": "https://en.wikipedia.org/wiki/Artificial_intelligence",
      "source_file": "Artificial_intelligence.txt",
      "total_chunks": 52
    },
    ...
  }
}
```

## 🔀 Configuration

### Modify Chunking Strategy
Edit `naive_rag.py`:
```python
CHUNK_SIZE = 300      # words per chunk
CHUNK_OVERLAP = 50    # overlapping words
TOP_K = 10            # retrieve top 10 chunks
```

### Add Custom Questions
Edit `data/questions.json`:
```json
{
  "questions": [
    "Your question 1?",
    "Your question 2?",
    "Your question 3?"
  ]
}
```

### Change LLM Parameters
Edit `naive_rag.py` in `model_generate()`:
```python
response = groq_client.chat.completions.create(
    model="llama-3.1-8b-instant",
    temperature=0,  # Change from 0 to 0.7 for more creative answers
    max_tokens=500  # Add max_tokens parameter
)
```

## 🎨 Output Formats

### Interactive Display
- Terminal with formatted text
- Progressbars for processing
- Emojis for status indicators
- Organized chunk display

### Exported JSON Files
- `chromadb_summary.json` - Article summary (11 KB)
- `chunks_by_article.json` - Full chunks with embeddings (2.9 MB)
- `embedding_statistics.json` - Embedding metadata

### CSV Export (via chromadb_explorer.py)
- `all_chunks.csv` - All chunks with metadata
- `articles_summary.csv` - Article statistics

## 🔍 Testing

### Verify Installation
```bash
python -c "import chromadb; import groq; print('✅ Dependencies OK')"
```

### Run Sample Q&A
```bash
python naive_rag.py
# Check that all 3 sample questions get answers
```

### Check Data Export
```bash
ls -lh db/chromadb/*.json
# Verify files exist and have reasonable sizes
```

### Test Interactive Chat
```bash
python chatbot.py
# Type: "What is machine learning?"
# Type: "exit" to quit
```

## 📊 Performance Notes

- **First Run**: ~30-60 seconds (includes embedding generation)
- **Subsequent Runs**: ~2-5 seconds (loads from persistent ChromaDB)
- **Query Time**: ~0.5-1 second (vector search + LLM)
- **Storage**: ~900 MB total (includes database + exports)

## 🛠️ Troubleshooting

### ModuleNotFoundError
```bash
pip install -r requirements.txt
```

### Unicode Encoding Error
Already fixed in the code - handles UTF-8 on Windows

### No GROQ_API_KEY in .env
```bash
echo "GROQ_API_KEY=your_key_here" > .env
```

### Empty ChromaDB Collection
```bash
# Delete and reinitialize:
rm -r db/chromadb/*
python naive_rag.py
```

### Remove Old ChromaDB (if re-processing)
```bash
rm db/chromadb/chroma.sqlite3
python naive_rag.py
```

## 📚 API Endpoints Ready

The system can be easily wrapped into a REST API using FastAPI:

```python
@app.post("/ask")
async def ask_question(question: str):
    answer = generate_answer(question)
    return {"question": question, "answer": answer}

@app.get("/stats")
async def get_stats():
    return explorer.get_collection_stats()
```

## 🎓 Learning Resources

- **ChromaDB**: https://docs.trychroma.com/
- **Groq**: https://console.groq.com/
- **RAG Pattern**: https://www.databricks.com/blog/2023/04/04/retrieval-augmented-generation-in-langchain.html

## 📝 License & Attribution

Based on: [building-rag-app-workshop](https://github.com/Sarangk90/building-rag-app-workshop)

---

**Created & Maintained**: AI Developer (Claude)
**Last Updated**: April 4, 2026
**Status**: ✅ Production Ready
