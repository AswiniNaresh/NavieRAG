# NavieRAG - Quick Reference Guide

## 🎯 What You Now Have

A **professional-grade RAG chatbot** that:
- Processes **59 Wikipedia articles** (~2.5 MB)
- Creates **1,281 semantic chunks**
- Retrieves **top 10 relevant chunks** per query
- Generates **accurate answers** with Groq LLM
- **Stores everything persistently** in ChromaDB
- **Exports data in readable JSON format**

## 🚀 3-Step Quick Start

### Step 1: First Time Setup
```bash
cd NavieRAG
pip install -r requirements.txt
python naive_rag.py
```
⏱️ Takes ~30-60 seconds on first run
✅ Creates database, processes chunks, exports JSON

### Step 2: Run Interactive Chat
```bash
python chatbot.py
```
Type your questions and get answers with retrieved chunks shown!

### Step 3: View Data
```bash
python scripts/chromadb_explorer.py
```
Explore articles, statistics, and export data

---

## 📚 Quick Commands

### Main Functions
| Command | Purpose |
|---------|---------|
| `python naive_rag.py` | Process articles & run 3 sample Q&A |
| `python chatbot.py` | Interactive chatbot |
| `python chatbot.py --batch` | Batch process questions.json |
| `python chatbot.py --demo` | Run 3 demo questions |
| `python scripts/chromadb_explorer.py` | Explore ChromaDB data |

### Chatbot Commands (inside interactive mode)
| Command | Purpose |
|---------|---------|
| Ask any question | Get answer with top 10 relevant chunks |
| `stats` | Show embedding statistics |
| `log` | Show conversation summary |
| `exit` | Exit chatbot |

---

## 📊 System Contents

### 59 Articles Included
Algorithm, Artificial Intelligence, Neural Networks, BERT, Bayesian Networks, Big Data, Bioinformatics, Biology, Claude Shannon, Deep Learning, Reinforcement Learning, Natural Language Processing, Transformers, Statistics, Linear Algebra, Cryptography, Robotics, Psychology, and **43 more**...

### Key Statistics
- **Total Chunks**: 1,281
- **Embedding Dimension**: 384
- **Retrieval Strategy**: Top 10 chunks by similarity
- **LLM**: Groq (llama-3.1-8b-instant)
- **Storage**: Persistent ChromaDB in `db/chromadb/`

---

## 💾 Exported Data

These files update automatically after running `python naive_rag.py`:

| File | Size | Contents |
|------|------|----------|
| `db/chromadb/chromadb_summary.json` | 11 KB | Summary of all articles & chunks |
| `db/chromadb/chunks_by_article.json` | 2.9 MB | Full chunks with embedding previews |
| `db/chromadb/chroma.sqlite3` | ~450 MB | Vector database |

All data is **human-readable JSON** - you can open and inspect it!

---

## 🎮 Interactive Chatbot Example

```
📝 You: What is deep learning?

📚 Retrieved 10 most relevant chunks:
[Chunk #1 - Similarity: 0.6809]
From: Deep learning
Text: In machine learning, deep learning (DL) focuses on utilizing...
[... 9 more chunks ...]

⭐ Bot: Deep learning is a subset of machine learning that uses...
```

---

## ⚙️ Customization Guide

### Add More Questions
Edit `data/questions.json`:
```json
{
  "questions": [
    "What is machine learning?",
    "Explain neural networks",
    "Your custom question here"
  ]
}
```

### Change Chunk Size
Edit `naive_rag.py`:
```python
CHUNK_SIZE = 500       # Make chunks larger (default: 300)
CHUNK_OVERLAP = 100    # More overlap (default: 50)
TOP_K = 20             # Retrieve more chunks (default: 10)
```

---

## 🐛 Troubleshooting

| Problem | Solution |
|---------|----------|
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` |
| `GROQ_API_KEY not found` | Add `GROQ_API_KEY=...` to `.env` file |
| `Empty database` | Delete `db/chromadb/` and run `python naive_rag.py` again |
| Slow on first run | Normal! Embedding generation takes time. Subsequent runs are fast. |

---

## 🗂️ File Structure Reference

```
NavieRAG/
├── naive_rag.py ................... Main RAG system
├── chatbot.py ..................... Interactive interface
├── requirements.txt ............... Dependencies
├── .env ........................... API keys
│
├── scripts/
│   ├── extended_article_loader.py. Article loader
│   └── chromadb_explorer.py ....... Data explorer
│
├── data/
│   ├── extended_wiki_articles/ .... 59 Wikipedia articles (.txt)
│   └── questions.json ............. Test questions
│
└── db/chromadb/ ................... Vector database
    ├── chromadb_summary.json ...... Auto-exported summary
    └── chunks_by_article.json ..... Auto-exported chunks
```

---

## 📈 Performance Notes

- **First run**: 30-60 seconds (generates embeddings)
- **Subsequent runs**: 2-5 seconds (loads from cache)
- **Query time**: 0.5-1 second (search + generation)
- **Storage needed**: ~1 GB total

---

## 🎯 Use Cases

✅ **Knowledge Base QA** - Ask questions about AI/ML topics
✅ **Document Search** - Find relevant content across 59 articles
✅ **Research Assistant** - Get answers with source citations
✅ **Educational Tool** - Learn interactively with context
✅ **Data Analysis** - Explore article statistics and embeddings

---

## 💡 Pro Tips

1. **First run is slow** - Embedding generation takes time. Coffee break! ☕
2. **No API costs** - ChromaDB embeddings are free (local)
3. **Everything is persistent** - Database survives script restarts
4. **Data is readable** - JSON files can be analyzed with any tool
5. **Easy to extend** - Add more articles just by copying .txt files
6. **Batch mode** - Process multiple questions at once without interaction

---

## 🔗 Next Steps

1. **Run the system**: `python naive_rag.py`
2. **Chat interactively**: `python chatbot.py`
3. **Explore data**: `python scripts/chromadb_explorer.py`
4. **Customize**: Edit questions.json or article files
5. **Deploy**: Wrap in REST API or chatbot interface

---

**Questions?** Check SYSTEM_DOCUMENTATION.md for detailed info!
