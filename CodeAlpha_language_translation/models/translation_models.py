"""
Data models for Language Translation Tool
Defines the core data structures used throughout the application
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class TranslationRequest:
    """
    Represents a translation request with source text and language information
    
    Attributes:
        text: The text to be translated
        source_language: Language code of the source text
        target_language: Language code for the translation
    """
    text: str
    source_language: str
    target_language: str
    
    def validate(self) -> bool:
        """
        Validate that all fields are non-empty and languages differ
        
        Returns:
            True if the request is valid, False otherwise
        """
        return (
            bool(self.text.strip()) and
            bool(self.source_language) and
            bool(self.target_language) and
            self.source_language != self.target_language
        )


@dataclass
class TranslationResponse:
    """
    Represents a translation response from the API
    
    Attributes:
        translated_text: The translated text
        source_language: Language code of the source text
        target_language: Language code of the translation
        confidence: Confidence score of the translation (0.0 to 1.0)
    """
    translated_text: str
    source_language: str
    target_language: str
    confidence: float = 0.0
    
    def is_valid(self) -> bool:
        """
        Check if response contains valid translated text
        
        Returns:
            True if the response contains non-empty translated text
        """
        return bool(self.translated_text.strip())


@dataclass
class LanguageInfo:
    """
    Represents information about a language
    
    Attributes:
        code: Language code (e.g., 'en', 'es', 'fr')
        name: Human-readable language name (e.g., 'English', 'Spanish')
    """
    code: str
    name: str
    
    def __str__(self) -> str:
        """
        String representation of the language
        
        Returns:
            Formatted string with name and code
        """
        return f"{self.name} ({self.code})"
    
    def __repr__(self) -> str:
        """
        Developer-friendly representation
        
        Returns:
            String representation for debugging
        """
        return f"LanguageInfo(code='{self.code}', name='{self.name}')"
