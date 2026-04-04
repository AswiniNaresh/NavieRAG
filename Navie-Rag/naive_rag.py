"""
NavieRAG: Extended Dataset Chatbot with ChromaDB
================================================

Comprehensive Retrieval-Augmented Generation (RAG) implementation using:
- Extended Wikipedia articles (59 articles, ~2.5 MB)
- ChromaDB for persistent vector storage
- Groq LLM for answer generation

Features:
- Automatic loading of all extended wiki articles
- Top 10 relevant chunk retrieval
- Readable embedding and chunk visualization
- Persistent storage in db/chromadb/
"""

import sys
import json
import io
import os
from pathlib import Path
from dotenv import load_dotenv, find_dotenv
from tqdm import tqdm
from datetime import datetime

# Handle UTF-8 encoding for Windows console
if sys.stdout.encoding and sys.stdout.encoding.lower() not in ['utf-8', 'utf8']:
    if os.name == 'nt':  # Windows
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Load environment variables
load_dotenv(find_dotenv())

# Add scripts directory to path
sys.path.insert(0, str(Path(__file__).parent / 'scripts'))

from extended_article_loader import load_extended_articles, get_article_statistics
from groq import Groq
import chromadb

# ============================================================================
# CONFIGURATION
# ============================================================================

db_dir = Path(__file__).parent / "db" / "chromadb"
db_dir.mkdir(parents=True, exist_ok=True)

chroma_client = chromadb.PersistentClient(path=str(db_dir))
collection_name = "wikipedia_articles_extended"
collection = None  # Will be initialized during setup
groq_client = Groq()  # For LLM generation

# Chunking parameters
CHUNK_SIZE = 300  # words
CHUNK_OVERLAP = 50  # words
TOP_K = 50  # Retrieve top 10 chunks

# ============================================================================
# TEXT PROCESSING
# ============================================================================


def chunk_text(text, chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP):
    """
    Split text into overlapping word-based chunks.

    Args:
        text: Input text to chunk
        chunk_size: Number of words per chunk
        overlap: Number of overlapping words between chunks

    Returns:
        List of text chunks
    """
    words = text.split()
    return [' '.join(words[i:i + chunk_size])
            for i in range(0, len(words), chunk_size - overlap)]


# ============================================================================
# VECTOR SEARCH & RETRIEVAL
# ============================================================================


def vector_search(query, top_k=TOP_K):
    """
    Search for similar documents using ChromaDB's vector similarity.

    Args:
        query: Query text
        top_k: Number of top results to return

    Returns:
        List of search results with relevance scores
    """
    if collection is None:
        return []

    results = collection.query(
        query_texts=[query],
        n_results=top_k,
        include=['documents', 'metadatas', 'distances']
    )

    # Format results with relevance scores
    formatted_results = []
    if results and results['documents'] and len(results['documents']) > 0:
        for i, (doc, metadata, distance) in enumerate(
            zip(results['documents'][0], results['metadatas'][0], results['distances'][0])
        ):
            # Convert distance to similarity (cosine distance -> similarity)
            similarity = 1 - distance if distance is not None else 0
            formatted_results.append({
                "rank": i + 1,
                "text": doc,
                "title": metadata.get("title", "Unknown"),
                "url": metadata.get("url", ""),
                "chunk_index": metadata.get("chunk_index", 0),
                "source_file": metadata.get("source_file", ""),
                "similarity_score": round(similarity, 4),
                "distance": round(distance, 4) if distance is not None else 0
            })

    return formatted_results


# ============================================================================
# LLM GENERATION
# ============================================================================


def model_generate(prompt, model="llama-3.1-8b-instant"):
    """
    Generate text using Groq's chat model.

    Args:
        prompt: Input prompt
        model: Model to use (default: llama-3.1-8b-instant)

    Returns:
        Generated text
    """
    messages = [{"role": "user", "content": prompt}]
    response = groq_client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=0,
    )
    return response.choices[0].message.content


def prompt_template(question, context):
    """
    Create a RAG prompt with context and question.

    Args:
        question: User question
        context: Retrieved context (list of search results)

    Returns:
        Formatted prompt string
    """
    context_str = "\n\n---\n\n".join([
        f"Source: {c['title']}\nChunk {c['chunk_index']}: {c['text'][:300]}..."
        for c in context[:TOP_K]
    ])

    return f"""You are an AI Assistant that provides accurate answers based on the provided context.
Use the following pieces of context to answer the user's question.
If the answer is not in the context, clearly state that.
Keep your answer concise and well-structured.

CONTEXT:
{context_str}

USER QUESTION: {question}

ANSWER (in markdown):"""


# ============================================================================
# RAG INITIALIZATION
# ============================================================================


def initialize_rag():
    """
    Initialize RAG system by loading all extended articles and building ChromaDB index.
    Auto-discovers all articles from extended_wiki_articles folder.
    """
    global collection

    print("\n" + "="*80)
    print("INITIALIZING RAG SYSTEM")
    print("="*80)

    # Load all extended articles
    print("\n📚 Loading extended Wikipedia articles...")
    data_dir = Path(__file__).parent / "data" / "extended_wiki_articles"

    try:
        articles = load_extended_articles(str(data_dir))
    except Exception as e:
        print(f"❌ Error loading articles: {e}")
        return False

    # Display statistics
    stats = get_article_statistics(articles)
    print(f"\n✅ Successfully loaded {stats['total_articles']} articles")
    print(f"📊 Total content: {stats['total_content_length']:,} characters")

    # Create chunks and metadata
    print("\n✂️  Creating text chunks...")
    corpus = []
    metadata_list = []
    ids = []

    for article in tqdm(articles, desc="Processing articles"):
        chunks = chunk_text(article["content"])
        for idx, chunk in enumerate(chunks):
            corpus.append(chunk)
            metadata_list.append({
                "title": article["title"],
                "url": article["url"],
                "chunk_index": idx,
                "total_chunks_in_article": len(chunks),
                "source_file": Path(article["file_path"]).name,
                "fetched_at": article["fetched_at"],
                "content_length": article["content_length"]
            })
            ids.append(f"{article['title'].replace(' ', '_')}_chunk_{idx}")

    print(f"\n✅ Created {len(corpus)} chunks")

    # Create or get ChromaDB collection
    print("\n🗄️  Setting up ChromaDB collection...")
    try:
        chroma_client.delete_collection(name=collection_name)
        print(f"   Deleted existing collection")
    except:
        pass

    collection = chroma_client.create_collection(
        name=collection_name,
        metadata={"hnsw:space": "cosine"}
    )

    # Add documents to ChromaDB (embeddings are generated automatically)
    print("📈 Adding documents and generating embeddings...")
    collection.add(
        documents=corpus,
        metadatas=metadata_list,
        ids=ids
    )

    print(f"\n✅ RAG system initialized successfully!")
    print(f"   Collection: {collection_name}")
    print(f"   Documents: {len(corpus)}")
    print(f"   Embedding model: ChromaDB default (384 dimensions)")
    print(f"   Storage: {db_dir}")

    return True


# ============================================================================
# VISUALIZATION & DEBUGGING
# ============================================================================


def display_chromadb_data(show_all_chunks=False, max_chunks_per_article=3):
    """
    Display all chunks, embeddings, and metadata stored in ChromaDB in readable format.

    Args:
        show_all_chunks: If True, show all chunks. If False, show preview.
        max_chunks_per_article: Max chunks to show per article when show_all_chunks=False
    """
    if collection is None:
        print("Collection not initialized. Run initialize_rag() first.")
        return

    # Get all data from collection
    all_data = collection.get(include=['documents', 'metadatas', 'embeddings'])

    print("\n" + "="*80)
    print("CHROMADB DATA SUMMARY")
    print("="*80)
    print(f"\nTotal documents stored: {len(all_data['ids'])}")
    print(f"Collection name: {collection_name}")

    # Group by article title
    articles_dict = {}
    for idx, (doc_id, document, metadata, embedding) in enumerate(
        zip(all_data['ids'], all_data['documents'], all_data['metadatas'], all_data['embeddings'])
    ):
        title = metadata.get('title', 'Unknown')
        if title not in articles_dict:
            articles_dict[title] = []

        articles_dict[title].append({
            'id': doc_id,
            'chunk': document,
            'metadata': metadata,
            'embedding': embedding,
            'embedding_dim': len(embedding) if (embedding is not None and hasattr(embedding, '__len__')) else 0
        })

    # Display by article
    for article_title in sorted(articles_dict.keys()):
        chunks = articles_dict[article_title]
        print(f"\n{'-'*80}")
        print(f"ARTICLE: {article_title}")
        print(f"{'-'*80}")
        print(f"Total chunks: {len(chunks)}")
        print(f"URL: {chunks[0]['metadata'].get('url', 'N/A')}")
        print(f"Source: {chunks[0]['metadata'].get('source_file', 'N/A')}")
        print(f"Fetched: {chunks[0]['metadata'].get('fetched_at', 'N/A')}")

        # Show chunks
        chunks_to_show = chunks if show_all_chunks else chunks[:max_chunks_per_article]
        for i, chunk_data in enumerate(chunks_to_show):
            print(f"\n  CHUNK #{chunk_data['metadata'].get('chunk_index', i)}")
            print(f"  {'─'*76}")
            print(f"  Text preview: {chunk_data['chunk'][:100]}...")
            print(f"  Text length: {len(chunk_data['chunk'])} chars")
            print(f"  Embedding dim: {chunk_data['embedding_dim']}")

        if not show_all_chunks and len(chunks) > max_chunks_per_article:
            print(f"\n  ... and {len(chunks) - max_chunks_per_article} more chunks")


def display_embedding_statistics():
    """
    Display statistics about embeddings stored in ChromaDB.
    """
    if collection is None:
        print("Collection not initialized. Run initialize_rag() first.")
        return

    all_data = collection.get(include=['metadatas', 'embeddings'])

    print("\n" + "="*80)
    print("EMBEDDING STATISTICS")
    print("="*80)

    total_embeddings = len(all_data['ids'])
    embedding_dim = 0
    try:
        if hasattr(all_data['embeddings'], '__len__') and len(all_data['embeddings']) > 0:
            first_embedding = all_data['embeddings'][0]
            embedding_dim = len(first_embedding) if first_embedding is not None else 0
    except:
        embedding_dim = 0

    print(f"\nTotal embeddings: {total_embeddings}")
    print(f"Embedding dimension: {embedding_dim}")

    # Count by article
    article_counts = {}
    for metadata in all_data['metadatas']:
        title = metadata.get('title', 'Unknown')
        article_counts[title] = article_counts.get(title, 0) + 1

    print(f"\nChunks per article:")
    for title in sorted(article_counts.keys()):
        count = article_counts[title]
        print(f"  {title}: {count} chunks")


def export_chromadb_to_json(output_dir=None):
    """
    Export ChromaDB data to readable JSON files for inspection.

    Args:
        output_dir: Directory to save JSON files. Defaults to db/chromadb/
    """
    if collection is None:
        print("Collection not initialized. Run initialize_rag() first.")
        return

    if output_dir is None:
        output_dir = db_dir

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    all_data = collection.get(include=['documents', 'metadatas', 'embeddings'])

    # Export 1: Summary
    embedding_dim = 0
    try:
        if hasattr(all_data['embeddings'], '__len__') and len(all_data['embeddings']) > 0:
            first_embedding = all_data['embeddings'][0]
            embedding_dim = len(first_embedding) if first_embedding is not None else 0
    except:
        embedding_dim = 0

    summary = {
        "export_date": datetime.now().isoformat(),
        "total_chunks": len(all_data['ids']),
        "collection_name": collection_name,
        "embedding_dimension": embedding_dim,
    }

    # Group data by article for export
    articles_data = {}
    for doc_id, document, metadata, embedding in zip(
        all_data['ids'], all_data['documents'], all_data['metadatas'], all_data['embeddings']
    ):
        title = metadata.get('title', 'Unknown')
        if title not in articles_data:
            articles_data[title] = {
                "url": metadata.get('url', ''),
                "source_file": metadata.get('source_file', ''),
                "total_chunks": 0,
                "chunks": []
            }

        articles_data[title]['chunks'].append({
            "chunk_id": doc_id,
            "chunk_index": metadata.get('chunk_index', 0),
            "text": document,
            "text_length": len(document),
            "embedding_preview": list(embedding[:5]) if embedding is not None and len(embedding) > 0 else []  # First 5 values
        })
        articles_data[title]['total_chunks'] += 1

    # Add article summaries to summary
    summary['articles'] = {
        title: {
            "url": data['url'],
            "source_file": data['source_file'],
            "total_chunks": data['total_chunks']
        }
        for title, data in articles_data.items()
    }

    # Write summary
    summary_file = output_dir / "chromadb_summary.json"
    with open(summary_file, 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=2)
    print(f"✅ Exported summary to: {summary_file}")

    # Write detailed chunks by article
    chunks_file = output_dir / "chunks_by_article.json"
    with open(chunks_file, 'w', encoding='utf-8') as f:
        json.dump(articles_data, f, indent=2)
    print(f"✅ Exported chunks to: {chunks_file}")

    print(f"\n📊 Exported data:")
    print(f"   - {len(articles_data)} articles")
    print(f"   - {len(all_data['ids'])} total chunks")
    print(f"   - Embedding dimension: {summary['embedding_dimension']}")


# ============================================================================
# CHATBOT FLOW
# ============================================================================


def generate_answer(question, show_retrieved_chunks=True):
    """
    Generate answer to a question using RAG.

    Args:
        question: User question
        show_retrieved_chunks: Whether to display retrieved chunks

    Returns:
        Generated answer
    """
    search_result = vector_search(question, top_k=TOP_K)

    if show_retrieved_chunks:
        print(f"\n📚 Retrieved {len(search_result)} most relevant chunks:")
        print(f"{'-'*80}")
        for result in search_result:
            print(f"\n[Chunk #{result['rank']} - Similarity: {result['similarity_score']:.4f}]")
            print(f"From: {result['title']}")
            print(f"Text: {result['text'][:150]}...")

    prompt = prompt_template(question, search_result)
    answer = model_generate(prompt)
    return answer


# ============================================================================
# MAIN EXECUTION
# ============================================================================


if __name__ == "__main__":
    # Initialize RAG system with all extended articles
    if not initialize_rag():
        print("❌ Failed to initialize RAG system")
        sys.exit(1)

    # Export data to JSON for inspection
    print("\n💾 Exporting data to JSON files...")
    export_chromadb_to_json()

    # Display statistics
    display_embedding_statistics()

    # Load questions
    questions_file = Path(__file__).parent / "data" / "questions.json"
    questions = []

    if questions_file.exists():
        try:
            with open(questions_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                questions = data.get('questions', [])
                print(f"\n✅ Loaded {len(questions)} questions from {questions_file}")
        except Exception as e:
            print(f"⚠️  Could not load questions: {e}")

    # Default questions if file doesn't exist
    if not questions:
        questions = [
            "What is deep learning and how does it work?",
            "What are neural networks?",
            "Explain the difference between supervised and unsupervised learning",
            "What is reinforcement learning?"
        ]
        print(f"\n Using {len(questions)} default questions")

    # Run RAG queries
    print("\n" + "="*80)
    print("RUNNING RAG CHATBOT")
    print("="*80)

    for idx, question in enumerate(questions[:3], 1):  # Run first 3 questions
        print(f"\n\n{'='*80}")
        print(f"QUESTION {idx}: {question}")
        print(f"{'='*80}")
        try:
            answer = generate_answer(question, show_retrieved_chunks=True)
            print(f"\n⭐ ANSWER:\n{answer}")
        except Exception as e:
            print(f"❌ Error generating answer: {e}")

    print("\n" + "="*80)
    print("RAG CHATBOT COMPLETED")
    print("="*80)
