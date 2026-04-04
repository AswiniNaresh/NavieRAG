"""
ChromaDB Explorer - Advanced Visualization and Export Utilities
================================================================

Provides tools to explore and export ChromaDB collections in human-readable formats.
Useful for debugging, analysis, and data inspection.

Features:
- Collection statistics and summaries
- Per-article chunk analysis
- Export to readable JSON/CSV formats
- Embedding statistics and analysis
"""

import json
import csv
from pathlib import Path
from typing import Dict, List, Tuple
from datetime import datetime
import sys

# Import ChromaDB
import chromadb


class ChromaDBExplorer:
    """Helper class to explore and visualize ChromaDB collections."""

    def __init__(self, db_path: str, collection_name: str = "wikipedia_articles_extended"):
        """
        Initialize ChromaDB Explorer.

        Args:
            db_path: Path to ChromaDB persistent storage
            collection_name: Name of collection to explore
        """
        self.db_path = Path(db_path)
        self.collection_name = collection_name
        self.client = chromadb.PersistentClient(path=str(self.db_path))

        try:
            self.collection = self.client.get_collection(name=collection_name)
        except Exception as e:
            print(f"❌ Error: Collection '{collection_name}' not found: {e}")
            self.collection = None

    def get_collection_stats(self) -> Dict:
        """
        Get comprehensive statistics about the collection.

        Returns:
            Dictionary with collection statistics
        """
        if self.collection is None:
            return {}

        all_data = self.collection.get(include=['documents', 'metadatas', 'embeddings'])

        total_chunks = len(all_data['ids'])
        total_docs = len(set(m.get('source_file') for m in all_data['metadatas']))
        embedding_dim = len(all_data['embeddings'][0]) if all_data['embeddings'] else 0
        total_content_chars = sum(len(doc) for doc in all_data['documents'])

        # Get unique articles
        articles = {}
        for metadata in all_data['metadatas']:
            title = metadata.get('title', 'Unknown')
            if title not in articles:
                articles[title] = {
                    'chunks': 0,
                    'url': metadata.get('url', ''),
                    'source_file': metadata.get('source_file', '')
                }
            articles[title]['chunks'] += 1

        return {
            'collection_name': self.collection_name,
            'total_chunks': total_chunks,
            'total_articles': len(articles),
            'total_documents': total_docs,
            'embedding_dimension': embedding_dim,
            'total_content_characters': total_content_chars,
            'average_chunk_length': total_content_chars / total_chunks if total_chunks > 0 else 0,
            'articles': articles
        }

    def display_stats_summary(self):
        """Display collection statistics in a formatted manner."""
        stats = self.get_collection_stats()

        if not stats:
            print("No collection data available")
            return

        print("\n" + "="*80)
        print("CHROMADB COLLECTION STATISTICS")
        print("="*80)
        print(f"\nCollection: {stats['collection_name']}")
        print(f"Total chunks: {stats['total_chunks']:,}")
        print(f"Total articles: {stats['total_articles']}")
        print(f"Total source files: {stats['total_documents']}")
        print(f"Embedding dimension: {stats['embedding_dimension']}")
        print(f"Total content: {stats['total_content_characters']:,} characters")
        print(f"Average chunk size: {stats['average_chunk_length']:.0f} characters")

        print(f"\n{'Article':<40} {'Chunks':<10} {'Source':<30}")
        print("-"*80)
        for title, info in sorted(stats['articles'].items()):
            print(f"{title:<40} {info['chunks']:<10} {info['source_file']:<30}")

    def get_article_chunks(self, article_title: str) -> List[Dict]:
        """
        Get all chunks for a specific article.

        Args:
            article_title: Title of the article

        Returns:
            List of chunk dictionaries
        """
        if self.collection is None:
            return []

        all_data = self.collection.get(include=['documents', 'metadatas', 'embeddings'])

        chunks = []
        for doc_id, document, metadata, embedding in zip(
            all_data['ids'], all_data['documents'], all_data['metadatas'], all_data['embeddings']
        ):
            if metadata.get('title') == article_title:
                chunks.append({
                    'id': doc_id,
                    'chunk_index': metadata.get('chunk_index', 0),
                    'text': document,
                    'text_length': len(document),
                    'embedding_preview': embedding[:5] if embedding else [],
                    'metadata': metadata
                })

        # Sort by chunk index
        chunks.sort(key=lambda x: x['chunk_index'])
        return chunks

    def display_article_chunks(self, article_title: str, max_chunks: int = 5):
        """
        Display chunks for a specific article.

        Args:
            article_title: Title of the article
            max_chunks: Maximum number of chunks to display
        """
        chunks = self.get_article_chunks(article_title)

        if not chunks:
            print(f"No chunks found for article: {article_title}")
            return

        print("\n" + "="*80)
        print(f"CHUNKS FOR: {article_title}")
        print("="*80)
        print(f"Total chunks: {len(chunks)}\n")

        for chunk in chunks[:max_chunks]:
            print(f"Chunk #{chunk['chunk_index']}:")
            print(f"{'─'*80}")
            print(f"Text length: {chunk['text_length']} chars")
            print(f"Preview: {chunk['text'][:150]}...\n")

        if len(chunks) > max_chunks:
            print(f"... and {len(chunks) - max_chunks} more chunks")

    def export_to_json(self, output_dir: str) -> Dict[str, Path]:
        """
        Export collection to readable JSON files.

        Args:
            output_dir: Directory to save files

        Returns:
            Dictionary with paths to created files
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        if self.collection is None:
            return {}

        all_data = self.collection.get(include=['documents', 'metadatas', 'embeddings'])

        # Prepare data
        articles_data = {}
        summary_data = {
            'export_date': datetime.now().isoformat(),
            'collection_name': self.collection_name,
            'total_chunks': len(all_data['ids']),
            'embedding_dimension': len(all_data['embeddings'][0]) if all_data['embeddings'] else 0,
            'articles_summary': {}
        }

        for doc_id, document, metadata, embedding in zip(
            all_data['ids'], all_data['documents'], all_data['metadatas'], all_data['embeddings']
        ):
            title = metadata.get('title', 'Unknown')

            if title not in articles_data:
                articles_data[title] = {
                    'url': metadata.get('url', ''),
                    'source_file': metadata.get('source_file', ''),
                    'fetched_at': metadata.get('fetched_at', ''),
                    'chunks': []
                }

            articles_data[title]['chunks'].append({
                'chunk_id': doc_id,
                'index': metadata.get('chunk_index', 0),
                'text': document,
                'text_length': len(document),
                'embedding_first_5_values': embedding[:5] if embedding else [],
                'total_chunks_in_article': metadata.get('total_chunks_in_article', 0)
            })

        # Update summary with article counts
        for title, data in articles_data.items():
            summary_data['articles_summary'][title] = {
                'url': data['url'],
                'source_file': data['source_file'],
                'total_chunks': len(data['chunks'])
            }

        # Write files
        files = {}

        # Summary file
        summary_file = output_dir / "chromadb_summary.json"
        with open(summary_file, 'w', encoding='utf-8') as f:
            json.dump(summary_data, f, indent=2)
        files['summary'] = summary_file

        # Articles file
        articles_file = output_dir / "articles_and_chunks.json"
        with open(articles_file, 'w', encoding='utf-8') as f:
            json.dump(articles_data, f, indent=2)
        files['articles'] = articles_file

        # Embedding stats file
        embedding_stats = {
            'dimension': summary_data['embedding_dimension'],
            'total_embeddings': summary_data['total_chunks'],
            'articles_with_chunk_distribution': {
                title: len(data['chunks'])
                for title, data in articles_data.items()
            }
        }

        stats_file = output_dir / "embedding_statistics.json"
        with open(stats_file, 'w', encoding='utf-8') as f:
            json.dump(embedding_stats, f, indent=2)
        files['statistics'] = stats_file

        return files

    def export_to_csv(self, output_dir: str) -> Dict[str, Path]:
        """
        Export collection to CSV files.

        Args:
            output_dir: Directory to save files

        Returns:
            Dictionary with paths to created files
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        if self.collection is None:
            return {}

        all_data = self.collection.get(include=['documents', 'metadatas', 'embeddings'])

        files = {}

        # Chunks CSV
        chunks_file = output_dir / "all_chunks.csv"
        with open(chunks_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=[
                'article_title', 'chunk_index', 'total_chunks_in_article',
                'text_preview', 'text_length', 'source_file', 'url'
            ])
            writer.writeheader()

            for doc_id, document, metadata in zip(
                all_data['ids'], all_data['documents'], all_data['metadatas']
            ):
                writer.writerow({
                    'article_title': metadata.get('title', 'Unknown'),
                    'chunk_index': metadata.get('chunk_index', 0),
                    'total_chunks_in_article': metadata.get('total_chunks_in_article', 0),
                    'text_preview': document[:100],
                    'text_length': len(document),
                    'source_file': metadata.get('source_file', ''),
                    'url': metadata.get('url', '')
                })

        files['chunks'] = chunks_file

        # Articles summary CSV
        articles_file = output_dir / "articles_summary.csv"

        articles_dict = {}
        for metadata in all_data['metadatas']:
            title = metadata.get('title', 'Unknown')
            if title not in articles_dict:
                articles_dict[title] = {
                    'url': metadata.get('url', ''),
                    'source_file': metadata.get('source_file', ''),
                    'chunk_count': 0
                }
            articles_dict[title]['chunk_count'] += 1

        with open(articles_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['article_title', 'url', 'source_file', 'chunk_count'])
            writer.writeheader()

            for title, data in sorted(articles_dict.items()):
                writer.writerow({
                    'article_title': title,
                    'url': data['url'],
                    'source_file': data['source_file'],
                    'chunk_count': data['chunk_count']
                })

        files['articles'] = articles_file

        return files

    def print_export_summary(self, files: Dict[str, Path]):
        """Print summary of exported files."""
        if not files:
            print("No files were exported")
            return

        print("\n" + "="*80)
        print("EXPORT SUMMARY")
        print("="*80)
        for file_type, file_path in files.items():
            size_kb = file_path.stat().st_size / 1024
            print(f"✅ {file_type:<15} -> {file_path}")
            print(f"   Size: {size_kb:.1f} KB")


# ============================================================================
# COMMAND LINE INTERFACE
# ============================================================================


def main():
    """Main CLI for ChromaDB Explorer."""
    from pathlib import Path

    db_path = Path(__file__).parent.parent / "db" / "chromadb"

    if not db_path.exists():
        print(f"❌ ChromaDB path not found: {db_path}")
        print("Run naive_rag.py first to initialize the database")
        return

    # Create explorer
    explorer = ChromaDBExplorer(str(db_path))

    if explorer.collection is None:
        print("❌ Could not access collection")
        return

    # Display menu
    while True:
        print("\n" + "="*80)
        print("CHROMADB EXPLORER")
        print("="*80)
        print("\n1. View collection statistics")
        print("2. View chunks for specific article")
        print("3. Export to JSON")
        print("4. Export to CSV")
        print("5. Display all statistics")
        print("6. Exit")

        choice = input("\nEnter choice (1-6): ").strip()

        if choice == '1':
            explorer.display_stats_summary()

        elif choice == '2':
            explorer.display_stats_summary()
            article = input("\nEnter article title: ").strip()
            explorer.display_article_chunks(article, max_chunks=10)

        elif choice == '3':
            output_dir = db_path / "exports"
            print(f"\nExporting to JSON...")
            files = explorer.export_to_json(str(output_dir))
            explorer.print_export_summary(files)

        elif choice == '4':
            output_dir = db_path / "exports"
            print(f"\nExporting to CSV...")
            files = explorer.export_to_csv(str(output_dir))
            explorer.print_export_summary(files)

        elif choice == '5':
            explorer.display_stats_summary()
            stats = explorer.get_collection_stats()
            print(f"\n📊 Embedding Analysis:")
            print(f"   Dimension: {stats['embedding_dimension']}")
            print(f"   Total embeddings: {stats['total_chunks']}")

        elif choice == '6':
            print("\nGoodbye!")
            break

        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    main()
