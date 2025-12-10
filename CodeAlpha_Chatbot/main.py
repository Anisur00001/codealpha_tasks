"""
Main entry point for the FAQ Chatbot application.
"""
import argparse
import sys
from pathlib import Path

from faq_chatbot.database import FAQDatabase, FAQLoadError
from faq_chatbot.nlp import NLPPipeline, ModelNotFoundError
from faq_chatbot.matcher import SimilarityMatcher, EmptyDatabaseError
from faq_chatbot.controller import FAQChatbot
from faq_chatbot.interface import ChatInterface


def parse_arguments():
    """
    Parse command-line arguments.
    
    Returns:
        Parsed arguments
    """
    parser = argparse.ArgumentParser(
        description='FAQ Chatbot - Answer questions using NLP and similarity matching',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py
  python main.py --faq-file data/custom_faqs.json
  python main.py --threshold 0.5
  python main.py --faq-file data/custom_faqs.json --threshold 0.4
        """
    )
    
    parser.add_argument(
        '--faq-file',
        type=str,
        default='data/sample_faqs.json',
        help='Path to the FAQ JSON file (default: data/sample_faqs.json)'
    )
    
    parser.add_argument(
        '--threshold',
        type=float,
        default=0.3,
        help='Similarity threshold for confident matches (0.0-1.0, default: 0.3)'
    )
    
    parser.add_argument(
        '--model',
        type=str,
        default='en_core_web_sm',
        help='SpaCy model to use (default: en_core_web_sm)'
    )
    
    return parser.parse_args()


def initialize_components(faq_file: str, model: str, threshold: float):
    """
    Initialize all chatbot components.
    
    Args:
        faq_file: Path to FAQ JSON file
        model: SpaCy model name
        threshold: Similarity threshold
        
    Returns:
        Tuple of (chatbot, interface) if successful, None otherwise
    """
    try:
        # Validate FAQ file exists
        faq_path = Path(faq_file)
        if not faq_path.exists():
            print(f"Error: FAQ file not found: {faq_file}")
            print(f"Please ensure the file exists or specify a different file with --faq-file")
            return None
        
        # Validate threshold
        if not 0 <= threshold <= 1:
            print(f"Error: Threshold must be between 0 and 1, got {threshold}")
            return None
        
        print("Initializing FAQ Chatbot...")
        print(f"  FAQ File: {faq_file}")
        print(f"  Threshold: {threshold}")
        print(f"  NLP Model: {model}")
        print()
        
        # Initialize FAQ Database
        print("Loading FAQ database...")
        db = FAQDatabase()
        db.load_from_file(faq_file)
        print(f"  Loaded {db.get_faq_count()} FAQ entries")
        
        # Initialize NLP Pipeline
        print("Loading NLP model...")
        nlp = NLPPipeline(model=model)
        print("  NLP model loaded successfully")
        
        # Initialize Similarity Matcher
        print("Initializing similarity matcher...")
        matcher = SimilarityMatcher(nlp, db)
        matcher.set_threshold(threshold)
        print("  Similarity matcher ready")
        
        # Initialize FAQ Chatbot Controller
        print("Initializing chatbot controller...")
        chatbot = FAQChatbot(db, nlp, matcher)
        chatbot.initialize()
        print("  Chatbot initialized successfully")
        
        # Initialize Chat Interface
        print("Setting up chat interface...")
        interface = ChatInterface(chatbot)
        print("  Chat interface ready")
        print()
        
        return chatbot, interface
        
    except FileNotFoundError as e:
        print(f"Error: {e}")
        return None
    except FAQLoadError as e:
        print(f"Error loading FAQ data: {e}")
        return None
    except ModelNotFoundError as e:
        print(f"Error loading NLP model: {e}")
        print()
        print("To install the SpaCy model, run:")
        print(f"  python -m spacy download {model}")
        return None
    except EmptyDatabaseError as e:
        print(f"Error: {e}")
        return None
    except Exception as e:
        print(f"Unexpected error during initialization: {e}")
        import traceback
        traceback.print_exc()
        return None


def main():
    """Main entry point for the application."""
    # Parse command-line arguments
    args = parse_arguments()
    
    # Initialize components
    result = initialize_components(args.faq_file, args.model, args.threshold)
    
    if result is None:
        print("Failed to initialize chatbot. Exiting.")
        sys.exit(1)
    
    chatbot, interface = result
    
    # Start the chat interface
    try:
        interface.start()
    except KeyboardInterrupt:
        print("\nChatbot interrupted by user.")
    except Exception as e:
        print(f"\nError during chat: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    
    sys.exit(0)


if __name__ == "__main__":
    main()
