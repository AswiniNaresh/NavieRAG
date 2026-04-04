"""
Extended Article Loader for NavieRAG

Loads Wikipedia articles in .txt format from extended_wiki_articles folder.
Each article has a corresponding metadata JSON file.

Usage:
    from extended_article_loader import load_extended_articles
    articles = load_extended_articles("../data/extended_wiki_articles")
"""

import json
from pathlib import Path
from typing import List, Dict, Optional


def load_extended_articles(
    directory: str,
    article_names: Optional[List[str]] = None
) -> List[Dict[str, str]]:
    """
    Load Wikipedia articles from .txt files with metadata.

    Args:
        directory: Path to extended_wiki_articles directory
        article_names: Optional list of specific articles to load.
                       If None, loads all articles in directory.

    Returns:
        List of dictionaries with keys: title, content, url, fetched_at, file_path

    Raises:
        FileNotFoundError: If directory doesn't exist
        ValueError: If no articles are found

    Example:
        articles = load_extended_articles("./data/extended_wiki_articles")
        print(f"Loaded {len(articles)} articles")
    """
    data_dir = Path(directory)

    if not data_dir.exists():
        raise FileNotFoundError(f"Directory not found: {data_dir}")

    articles = []

    # Find all .txt files
    txt_files = sorted(data_dir.glob("*.txt"))

    if not txt_files:
        raise ValueError(f"No .txt files found in {data_dir}")

    # Filter by article_names if provided
    if article_names:
        article_names_lower = [name.lower().replace(" ", "_") for name in article_names]
        txt_files = [
            f for f in txt_files
            if f.stem.lower() in article_names_lower
        ]

    # Load each article with its metadata
    for txt_file in txt_files:
        # Get corresponding metadata file
        metadata_file = data_dir / f"{txt_file.stem}_metadata.json"

        # Read article content
        try:
            with open(txt_file, 'r', encoding='utf-8') as f:
                content = f.read()
        except Exception as e:
            print(f"Warning: Could not read {txt_file}: {e}")
            continue

        # Read metadata
        metadata = {}
        if metadata_file.exists():
            try:
                with open(metadata_file, 'r', encoding='utf-8') as f:
                    metadata = json.load(f)
            except Exception as e:
                print(f"Warning: Could not read metadata {metadata_file}: {e}")

        # Construct article dictionary
        article = {
            "title": metadata.get("title", txt_file.stem.replace("_", " ")),
            "content": content,
            "url": metadata.get("url", ""),
            "fetched_at": metadata.get("fetched_at", ""),
            "file_path": str(txt_file),
            "content_length": len(content)
        }

        articles.append(article)

    if not articles:
        raise ValueError(f"No articles could be loaded from {data_dir}")

    return articles


def get_article_statistics(articles: List[Dict]) -> Dict:
    """
    Get statistics about loaded articles.

    Args:
        articles: List of article dictionaries

    Returns:
        Dictionary with statistics
    """
    total_articles = len(articles)
    total_content_length = sum(a["content_length"] for a in articles)
    avg_article_length = total_content_length / total_articles if total_articles > 0 else 0

    return {
        "total_articles": total_articles,
        "total_content_length": total_content_length,
        "average_article_length": avg_article_length,
        "article_titles": [a["title"] for a in articles]
    }


if __name__ == "__main__":
    # Test loading
    try:
        data_dir = Path(__file__).parent.parent / "data" / "extended_wiki_articles"
        articles = load_extended_articles(str(data_dir))
        stats = get_article_statistics(articles)

        print(f"✅ Successfully loaded {stats['total_articles']} articles")
        print(f"📊 Total content: {stats['total_content_length']:,} characters")
        print(f"📈 Average article length: {stats['average_article_length']:,.0f} characters")
        print(f"\nArticles loaded:")
        for title in sorted(stats['article_titles']):
            print(f"  - {title}")
    except Exception as e:
        print(f"❌ Error: {e}")
