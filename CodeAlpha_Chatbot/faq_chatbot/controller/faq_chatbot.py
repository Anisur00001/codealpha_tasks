"""
FAQ Chatbot Controller for orchestrating the question-answering process.
"""
from typing import Optional


class FAQChatbot:
    """Orchestrates the FAQ question-answering process."""
    
    def __init__(self, faq_database, nlp_pipeline, similarity_matcher):
        """
        Initialize the FAQ chatbot controller.
        
        Args:
            faq_database: FAQDatabase instance
            nlp_pipeline: NLPPipeline instance
            similarity_matcher: SimilarityMatcher instance
        """
        self.faq_database = faq_database
        self.nlp_pipeline = nlp_pipeline
        self.similarity_matcher = similarity_matcher
        self._is_initialized = False
    
    def initialize(self) -> None:
        """
        Initialize the chatbot by preprocessing FAQ questions and fitting the matcher.
        
        This method must be called before get_answer() can be used.
        """
        # Preprocess all FAQ questions
        preprocessed_questions = []
        for faq in self.faq_database.get_all_faqs():
            preprocessed = self.nlp_pipeline.preprocess(faq.question)
            self.faq_database.set_preprocessed_question(faq.id, preprocessed)
            preprocessed_questions.append(preprocessed)
        
        # Fit the similarity matcher
        self.similarity_matcher.fit(preprocessed_questions)
        
        self._is_initialized = True
    
    def get_answer(self, user_question: str) -> str:
        """
        Get an answer for a user question.
        
        This method processes the user question through the complete pipeline:
        1. Preprocess the question using NLP pipeline
        2. Find the best matching FAQ using similarity matcher
        3. Check if the match confidence exceeds the threshold
        4. Return the answer or a fallback message
        
        Args:
            user_question: The user's question as a string
            
        Returns:
            The answer string (either from FAQ or fallback message)
            
        Raises:
            RuntimeError: If the chatbot hasn't been initialized
        """
        if not self._is_initialized:
            raise RuntimeError("Chatbot must be initialized before use. Call initialize() first.")
        
        # Preprocess the user question
        preprocessed_question = self.nlp_pipeline.preprocess(user_question)
        
        # Find the best matching FAQ
        best_faq_id, similarity_score = self.similarity_matcher.find_best_match(preprocessed_question)
        
        # Check if the match is confident enough
        if self.similarity_matcher.is_confident_match(similarity_score):
            # Return the FAQ answer
            return self.faq_database.get_answer(best_faq_id)
        else:
            # Return fallback message
            return self.get_fallback_message()
    
    def get_fallback_message(self) -> str:
        """
        Get the fallback message for low-confidence matches.
        
        Returns:
            A helpful fallback message
        """
        return (
            "I'm sorry, I couldn't find a good match for your question. "
            "Please try rephrasing your question or contact our support team for assistance."
        )
    
    def is_initialized(self) -> bool:
        """
        Check if the chatbot has been initialized.
        
        Returns:
            True if initialized, False otherwise
        """
        return self._is_initialized
    
    def set_threshold(self, threshold: float) -> None:
        """
        Set the confidence threshold for the similarity matcher.
        
        Args:
            threshold: Similarity threshold (must be between 0 and 1)
        """
        self.similarity_matcher.set_threshold(threshold)
    
    def get_threshold(self) -> float:
        """
        Get the current confidence threshold.
        
        Returns:
            Current threshold value
        """
        return self.similarity_matcher.get_threshold()
