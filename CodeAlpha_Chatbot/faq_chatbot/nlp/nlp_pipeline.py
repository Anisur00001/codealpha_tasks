"""
NLP Pipeline component for text preprocessing using SpaCy.
"""
import re
from typing import List
import spacy
from spacy.language import Language


class ModelNotFoundError(Exception):
    """Raised when the SpaCy model is not found."""
    pass


class NLPPipeline:
    """Handles text preprocessing using SpaCy."""
    
    def __init__(self, model: str = "en_core_web_sm"):
        """
        Initialize the NLP pipeline with a SpaCy model.
        
        Args:
            model: Name of the SpaCy model to use (default: en_core_web_sm)
            
        Raises:
            ModelNotFoundError: If the specified SpaCy model is not installed
        """
        try:
            self.nlp: Language = spacy.load(model)
        except OSError as e:
            raise ModelNotFoundError(
                f"SpaCy model '{model}' not found. "
                f"Please install it using: python -m spacy download {model}"
            ) from e
    
    def preprocess(self, text: str) -> str:
        """
        Preprocess text through the complete pipeline.
        
        This method orchestrates all preprocessing steps:
        1. Lowercase conversion
        2. Tokenization
        3. Special character removal
        4. Stopword removal
        5. Lemmatization
        6. Whitespace normalization
        
        Args:
            text: Input text to preprocess
            
        Returns:
            Preprocessed text as a single string
        """
        # Convert to lowercase
        text = text.lower()
        
        # Tokenize using SpaCy
        tokens = self.tokenize(text)
        
        # Remove stopwords
        tokens = self.remove_stopwords(tokens)
        
        # Lemmatize
        tokens = self.lemmatize(tokens)
        
        # Join tokens and normalize whitespace
        result = ' '.join(tokens)
        result = self._normalize_whitespace(result)
        
        return result
    
    def tokenize(self, text: str) -> List[str]:
        """
        Tokenize text using SpaCy and remove special characters.
        
        Args:
            text: Input text to tokenize
            
        Returns:
            List of tokens with special characters removed
        """
        # Process text with SpaCy
        doc = self.nlp(text)
        
        # Extract tokens and remove punctuation/special characters
        tokens = []
        for token in doc:
            # Skip punctuation and whitespace
            if not token.is_punct and not token.is_space:
                # Remove special characters from token
                cleaned = self._remove_special_chars(token.text)
                if cleaned:  # Only add non-empty tokens
                    tokens.append(cleaned)
        
        return tokens
    
    def remove_stopwords(self, tokens: List[str]) -> List[str]:
        """
        Remove stopwords from a list of tokens.
        
        Args:
            tokens: List of tokens
            
        Returns:
            List of tokens with stopwords removed
        """
        # Process tokens to check against stopword list
        filtered_tokens = []
        for token in tokens:
            # Check if token is a stopword
            doc = self.nlp(token)
            if len(doc) > 0 and not doc[0].is_stop:
                filtered_tokens.append(token)
        
        return filtered_tokens
    
    def lemmatize(self, tokens: List[str]) -> List[str]:
        """
        Lemmatize tokens using SpaCy.
        
        Args:
            tokens: List of tokens to lemmatize
            
        Returns:
            List of lemmatized tokens
        """
        lemmatized = []
        for token in tokens:
            doc = self.nlp(token)
            if len(doc) > 0:
                lemmatized.append(doc[0].lemma_)
            else:
                lemmatized.append(token)
        
        return lemmatized
    
    def _remove_special_chars(self, text: str) -> str:
        """
        Remove special characters from text, keeping only alphanumeric and spaces.
        
        Args:
            text: Input text
            
        Returns:
            Text with special characters removed
        """
        # Keep only alphanumeric characters and spaces
        cleaned = re.sub(r'[^a-zA-Z0-9\s]', '', text)
        return cleaned.strip()
    
    def _normalize_whitespace(self, text: str) -> str:
        """
        Normalize whitespace to single spaces.
        
        Args:
            text: Input text
            
        Returns:
            Text with normalized whitespace
        """
        # Replace multiple whitespace with single space
        normalized = re.sub(r'\s+', ' ', text)
        return normalized.strip()
