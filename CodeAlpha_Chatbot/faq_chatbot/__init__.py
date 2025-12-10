"""
FAQ Chatbot System - A natural language processing chatbot for answering FAQs.

This package provides a complete FAQ chatbot system that uses natural language
processing to match user questions with relevant answers from a FAQ database.

Main Components:
    - database: FAQ data loading and management
    - nlp: Text preprocessing using SpaCy
    - matcher: Similarity matching using TF-IDF and cosine similarity
    - controller: Chatbot orchestration and question-answering logic
    - interface: Command-line user interface

Example Usage:
    >>> from faq_chatbot.database import FAQDatabase
    >>> from faq_chatbot.nlp import NLPPipeline
    >>> from faq_chatbot.matcher import SimilarityMatcher
    >>> from faq_chatbot.controller import FAQChatbot
    >>> 
    >>> # Initialize components
    >>> db = FAQDatabase()
    >>> db.load_from_file('data/sample_faqs.json')
    >>> nlp = NLPPipeline()
    >>> matcher = SimilarityMatcher(nlp, db)
    >>> chatbot = FAQChatbot(db, nlp, matcher)
    >>> chatbot.initialize()
    >>> 
    >>> # Get answer
    >>> answer = chatbot.get_answer("What are your business hours?")
    >>> print(answer)

For command-line usage, run:
    python main.py
"""

__version__ = "1.0.0"
__author__ = "FAQ Chatbot Team"
__all__ = ['database', 'nlp', 'matcher', 'controller', 'interface']
