"""
NavieRAG Interactive Chatbot
=============================

Run this script to interact with the RAG system in an interactive conversation mode.
Features:
- Interactive Q&A with the RAG system
- View retrieved chunks and similarity scores
- Batch processing from questions file
- Logging of conversations
"""

import sys
import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict

# Add scripts to path
sys.path.insert(0, str(Path(__file__).parent / 'scripts'))

# Import RAG functions
from naive_rag import (
    initialize_rag, generate_answer, vector_search,
    collection, display_embedding_statistics, TOP_K
)


class ChatbotLogger:
    """Log chatbot conversations for analysis."""

    def __init__(self, log_dir: Path = None):
        """
        Initialize chatbot logger.

        Args:
            log_dir: Directory to save logs. Defaults to logs/ in project root.
        """
        if log_dir is None:
            log_dir = Path(__file__).parent / "logs" / "chatbot"
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)

        # Create log file for this session
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.log_file = self.log_dir / f"chat_log_{timestamp}.json"
        self.conversation = []

    def log_exchange(self, question: str, retrieved_chunks: List[Dict], answer: str):
        """
        Log a Q&A exchange.

        Args:
            question: User question
            retrieved_chunks: List of retrieved chunks with metadata
            answer: Generated answer
        """
        exchange = {
            'timestamp': datetime.now().isoformat(),
            'question': question,
            'retrieved_chunks_count': len(retrieved_chunks),
            'top_3_chunks': [
                {
                    'rank': chunk['rank'],
                    'title': chunk['title'],
                    'similarity': chunk['similarity_score'],
                    'text_preview': chunk['text'][:100]
                }
                for chunk in retrieved_chunks[:3]
            ],
            'answer': answer
        }
        self.conversation.append(exchange)

    def save(self):
        """Save conversation log to file."""
        with open(self.log_file, 'w', encoding='utf-8') as f:
            json.dump({
                'session_start': self.conversation[0]['timestamp'] if self.conversation else None,
                'conversation_length': len(self.conversation),
                'exchanges': self.conversation
            }, f, indent=2, ensure_ascii=False)

    def get_summary(self) -> str:
        """Get summary of conversation."""
        if not self.conversation:
            return "No conversations logged"

        return f"""
Conversation Summary:
- Questions asked: {len(self.conversation)}
- Average chunks retrieved: {sum(e['retrieved_chunks_count'] for e in self.conversation) / len(self.conversation):.1f}
- Log file: {self.log_file}
"""


class NavieRAGChatbot:
    """Interactive RAG Chatbot."""

    def __init__(self, show_chunks: bool = True, show_scores: bool = True):
        """
        Initialize chatbot.

        Args:
            show_chunks: Whether to display retrieved chunks
            show_scores: Whether to display similarity scores
        """
        self.show_chunks = show_chunks
        self.show_scores = show_scores
        self.logger = ChatbotLogger()
        self.initialized = False

    def initialize(self) -> bool:
        """
        Initialize RAG system.

        Returns:
            True if successful, False otherwise
        """
        print("\n" + "="*80)
        print("INITIALIZING NAIVERAG CHATBOT")
        print("="*80)

        if not initialize_rag():
            print("❌ Failed to initialize RAG system")
            return False

        self.initialized = True
        return True

    def display_retrieved_chunks(self, chunks: List[Dict], max_display: int = 5):
        """
        Display retrieved chunks with formatting.

        Args:
            chunks: List of retrieved chunks
            max_display: Maximum number of chunks to display
        """
        if not chunks:
            print("No relevant chunks found")
            return

        print(f"\n📚 Retrieved {len(chunks)} relevant chunks (showing top {min(len(chunks), max_display)}):")
        print(f"{'-'*80}")

        for chunk in chunks[:max_display]:
            score_display = f"[Similarity: {chunk['similarity_score']:.4f}]" if self.show_scores else ""
            print(f"\n#{chunk['rank']} {score_display}")
            print(f"From: {chunk['title']}")
            print(f"Source: {chunk['source_file']}")
            print(f"Chunk: {chunk['text'][:150]}...")

        if len(chunks) > max_display:
            print(f"\n... and {len(chunks) - max_display} more chunks")

    def process_question(self, question: str) -> str:
        """
        Process a user question and generate answer.

        Args:
            question: User question

        Returns:
            Generated answer
        """
        if not self.initialized:
            return "❌ Chatbot not initialized. Run initialize() first."

        # Retrieve chunks
        retrieved_chunks = vector_search(question, top_k=TOP_K)

        # Display chunks if enabled
        if self.show_chunks:
            self.display_retrieved_chunks(retrieved_chunks)

        # Generate answer
        print(f"\n🤖 Generating answer...")
        answer = generate_answer(question, show_retrieved_chunks=False)

        # Log exchange
        self.logger.log_exchange(question, retrieved_chunks, answer)

        return answer

    def interactive_chat(self):
        """Run interactive chat loop."""
        if not self.initialized:
            if not self.initialize():
                return

        print("\n" + "="*80)
        print("INTERACTIVE CHATBOT")
        print("="*80)
        print("\nCommands:")
        print("  'exit' - Exit chatbot")
        print("  'stats' - Show embedding statistics")
        print("  'log' - Show conversation log")
        print("  'help' - Show this help message")
        print("\nEnter your questions below:\n")

        while True:
            try:
                question = input("\n📝 You: ").strip()

                if not question:
                    continue

                if question.lower() in ['exit', 'quit', 'q']:
                    self.logger.save()
                    print("\n✅ Chatbot terminated.")
                    print(self.logger.get_summary())
                    break

                if question.lower() == 'stats':
                    display_embedding_statistics()
                    continue

                if question.lower() == 'log':
                    print(self.logger.get_summary())
                    continue

                if question.lower() == 'help':
                    print("\nCommands:")
                    print("  'exit' - Exit chatbot")
                    print("  'stats' - Show embedding statistics")
                    print("  'log' - Show conversation log")
                    continue

                # Process question
                answer = self.process_question(question)
                print(f"\n⭐ Bot: {answer}")

            except KeyboardInterrupt:
                print("\n\n✅ Chat interrupted by user")
                self.logger.save()
                break
            except Exception as e:
                print(f"\n❌ Error: {e}")

    def batch_process_questions(self, questions_file: str = None):
        """
        Process questions from file in batch mode.

        Args:
            questions_file: Path to JSON file with questions.
                           Defaults to data/questions.json
        """
        if not self.initialized:
            if not self.initialize():
                return

        if questions_file is None:
            questions_file = Path(__file__).parent / "data" / "questions.json"

        questions_file = Path(questions_file)

        if not questions_file.exists():
            print(f"❌ Questions file not found: {questions_file}")
            return

        # Load questions
        try:
            with open(questions_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                questions = data.get('questions', [])
        except Exception as e:
            print(f"❌ Error loading questions: {e}")
            return

        if not questions:
            print("❌ No questions found in file")
            return

        print("\n" + "="*80)
        print("BATCH PROCESSING QUESTIONS")
        print("="*80)
        print(f"Processing {len(questions)} questions from {questions_file}\n")

        for idx, question in enumerate(questions, 1):
            print(f"\n{'='*80}")
            print(f"Question {idx}/{len(questions)}: {question}")
            print(f"{'='*80}")

            try:
                answer = self.process_question(question)
                print(f"\n✅ Answer: {answer}")
            except Exception as e:
                print(f"❌ Error processing question: {e}")

        # Save log
        self.logger.save()
        print(self.logger.get_summary())

    def run_quick_demo(self):
        """Run a quick demo with sample questions."""
        if not self.initialized:
            if not self.initialize():
                return

        questions = [
            "What is deep learning?",
            "Explain neural networks",
            "What is artificial intelligence?"
        ]

        print("\n" + "="*80)
        print("QUICK DEMO")
        print("="*80)
        print(f"Running demo with {len(questions)} sample questions\n")

        for idx, question in enumerate(questions, 1):
            print(f"\n{'='*80}")
            print(f"Demo Question {idx}: {question}")
            print(f"{'='*80}")

            try:
                answer = self.process_question(question)
                print(f"\n✅ Answer: {answer}")
            except Exception as e:
                print(f"❌ Error: {e}")

        # Save log
        self.logger.save()
        print(self.logger.get_summary())


def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(
        description="NavieRAG Interactive Chatbot",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python chatbot.py                    # Interactive mode
  python chatbot.py --batch            # Batch process questions.json
  python chatbot.py --demo             # Run quick demo
  python chatbot.py --quiet            # Interactive mode without chunk display
        """
    )

    parser.add_argument(
        '--batch',
        action='store_true',
        help='Batch process questions from data/questions.json'
    )
    parser.add_argument(
        '--file',
        type=str,
        help='Path to custom questions JSON file (for batch mode)'
    )
    parser.add_argument(
        '--demo',
        action='store_true',
        help='Run quick demo with sample questions'
    )
    parser.add_argument(
        '--quiet',
        action='store_true',
        help='Hide retrieved chunks in output'
    )
    parser.add_argument(
        '--no-scores',
        action='store_true',
        help='Hide similarity scores'
    )

    args = parser.parse_args()

    # Create chatbot
    chatbot = NavieRAGChatbot(
        show_chunks=not args.quiet,
        show_scores=not args.no_scores
    )

    # Run appropriate mode
    if args.batch:
        chatbot.batch_process_questions(args.file)
    elif args.demo:
        chatbot.run_quick_demo()
    else:
        chatbot.interactive_chat()


if __name__ == "__main__":
    main()
