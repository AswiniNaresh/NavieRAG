"""
Wiki Article Loader - Load Wikipedia articles from local files
"""
import os
import json
from pathlib import Path


def load_existing_wiki_articles(directory, article_names=None):
    """
    Load Wikipedia articles from local JSON files.

    Args:
        directory: Path to the directory containing wiki articles
        article_names: Optional list of article names to load. If None, loads all articles.

    Returns:
        List of dictionaries with 'title', 'content', and 'url' keys
    """
    articles = []
    data_path = Path(directory)

    if not data_path.exists():
        print(f"Warning: Directory {directory} does not exist")
        return articles

    # Get list of files to load
    if article_names:
        filenames = [f"{name.replace(' ', '_')}.json" for name in article_names]
    else:
        filenames = [f for f in os.listdir(data_path) if f.endswith('.json')]

    for filename in filenames:
        file_path = data_path / filename
        if file_path.exists():
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    article = json.load(f)
                    articles.append(article)
            except Exception as e:
                print(f"Error loading {filename}: {e}")
        else:
            print(f"File not found: {file_path}")

    return articles
