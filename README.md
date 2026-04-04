# Naive RAG Implementation

A simple Retrieval-Augmented Generation (RAG) system using OpenAI embeddings and Qdrant vector database.

Based on: [building-rag-app-workshop/naive-rag](https://github.com/Sarangk90/building-rag-app-workshop/blob/main/naive-rag/01-naive-rag.ipynb)

## Project Structure

```
NavieRAG/
├── naive_rag.py              # Main RAG implementation
├── requirements.txt          # Python dependencies
├── .env.template            # Environment variables template
├── README.md                # This file
├── scripts/
│   └── wiki_article_loader.py   # Article loading utility
└── data/
    └── wiki_articles/       # Wikipedia article JSON files
        ├── Deep_learning.json
        └── Artificial_neural_network.json
```

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment

1. Copy `.env.template` to `.env`:
   ```bash
   cp .env.template .env
   ```

2. Add your OpenAI API key to `.env`:
   ```
   OPENAI_API_KEY=your_api_key_here
   ```

### 3. Add Wikipedia Articles

Place Wikipedia article JSON files in `data/wiki_articles/` directory. Each file should have:

```json
{
  "title": "Article Title",
  "url": "https://en.wikipedia.org/wiki/Article_Title",
  "content": "Full article text..."
}
```

Sample articles are already included.

## Usage

### Run the RAG System

```bash
python naive_rag.py
```

This will:
1. Load articles from `data/wiki_articles/`
2. Split content into chunks
3. Generate embeddings using OpenAI
4. Build a vector index in Qdrant
5. Answer example questions using the RAG pipeline

### Use Programmatically

```python
from naive_rag import initialize_rag, generate_answer

# Initialize with specific articles
initialize_rag(["Deep learning", "Artificial neural network"])

# Generate answers
answer = generate_answer("What does the word 'deep' in 'deep learning' refer?")
print(answer)
```

## How It Works

1. **Text Chunking**: Documents are split into overlapping chunks (300 words, 50-word overlap)
2. **Embedding Generation**: Each chunk is embedded using OpenAI's `text-embedding-3-small`
3. **Vector Search**: Query is embedded and matched against chunk embeddings using Qdrant
4. **Answer Generation**: Retrieved context is used to generate answers via GPT-4o

## Key Components

- **`chunk_text()`**: Splits text into overlapping word-based chunks
- **`openai_embedding()`**: Generates embeddings using OpenAI API
- **`vector_search()`**: Performs similarity search on indexed chunks
- **`model_generate()`**: Generates answers using OpenAI's chat model
- **`generate_answer()`**: Complete RAG pipeline

## Configuration

### Adjust Chunking Parameters

In `naive_rag.py`, modify `chunk_text()` call:
- `chunk_size`: Number of words per chunk (default: 300)
- `overlap`: Overlapping words between chunks (default: 50)

### Change Embedding Model

Update `openai_embedding()` function:
```python
model="text-embedding-3-small"  # current
model="text-embedding-3-large"  # for larger embeddings
```

### Change Generation Model

Update `model_generate()` function:
```python
model="gpt-4o"  # current
model="gpt-4"   # or other models
```

## Requirements

- Python 3.8+
- OpenAI API key
- Internet connection (for API calls)

## License

Based on the building-rag-app-workshop project.
