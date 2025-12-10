"""
Similarity Matcher component for finding best FAQ matches using TF-IDF and cosine similarity.
"""
from dataclasses import dataclass
from typing import Tuple, List
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np


@dataclass
class MatchResult:
    """Represents the result of a similarity match."""
    faq_id: int
    similarity_score: float
    answer: str
    is_confident: bool  # True if score > threshold


class EmptyDatabaseError(Exception):
    """Raised when attempting to match against an empty FAQ database."""
    pass


class SimilarityMatcher:
    """Matches user questions with FAQ questions using TF-IDF and cosine similarity."""
    
    def __init__(self, nlp_pipeline, faq_database):
        """
        Initialize the similarity matcher.
        
        Args:
            nlp_pipeline: NLPPipeline instance for text preprocessing
            faq_database: FAQDatabase instance containing FAQ data
        """
        self.nlp_pipeline = nlp_pipeline
        self.faq_database = faq_database
        self.vectorizer = TfidfVectorizer()
        self.faq_vectors = None
        self.faq_ids = []
        self.threshold = 0.3  # Default threshold
        self._is_fitted = False
    
    def fit(self, faq_questions: List[str]) -> None:
        """
        Fit the TF-IDF vectorizer on FAQ questions.
        
        Args:
            faq_questions: List of preprocessed FAQ questions
            
        Raises:
            EmptyDatabaseError: If the FAQ questions list is empty
        """
        if not faq_questions:
            raise EmptyDatabaseError("Cannot fit matcher with empty FAQ questions list")
        
        # Fit and transform FAQ questions to TF-IDF vectors
        self.faq_vectors = self.vectorizer.fit_transform(faq_questions)
        self._is_fitted = True
    
    def find_best_match(self, user_question: str) -> Tuple[int, float]:
        """
        Find the best matching FAQ for a user question.
        
        Args:
            user_question: Preprocessed user question
            
        Returns:
            Tuple of (faq_id, similarity_score) for the best match
            
        Raises:
            EmptyDatabaseError: If the matcher hasn't been fitted yet
        """
        if not self._is_fitted:
            raise EmptyDatabaseError("Matcher must be fitted before finding matches")
        
        if self.faq_database.get_faq_count() == 0:
            raise EmptyDatabaseError("FAQ database is empty")
        
        # Transform user question to TF-IDF vector
        user_vector = self.vectorizer.transform([user_question])
        
        # Compute cosine similarity with all FAQ vectors
        similarities = cosine_similarity(user_vector, self.faq_vectors)[0]
        
        # Find the index with highest similarity
        best_idx = int(np.argmax(similarities))
        best_score = float(similarities[best_idx])
        
        # Get the FAQ ID for the best match
        all_faqs = self.faq_database.get_all_faqs()
        best_faq_id = all_faqs[best_idx].id
        
        return best_faq_id, best_score
    
    def set_threshold(self, threshold: float) -> None:
        """
        Set the confidence threshold for matches.
        
        Args:
            threshold: Similarity threshold (must be between 0 and 1)
            
        Raises:
            ValueError: If threshold is not between 0 and 1
        """
        if not 0 <= threshold <= 1:
            raise ValueError(f"Threshold must be between 0 and 1, got {threshold}")
        self.threshold = threshold
    
    def get_threshold(self) -> float:
        """
        Get the current confidence threshold.
        
        Returns:
            Current threshold value
        """
        return self.threshold
    
    def is_confident_match(self, similarity_score: float) -> bool:
        """
        Check if a similarity score exceeds the confidence threshold.
        
        Args:
            similarity_score: The similarity score to check
            
        Returns:
            True if score exceeds threshold, False otherwise
        """
        return similarity_score > self.threshold
