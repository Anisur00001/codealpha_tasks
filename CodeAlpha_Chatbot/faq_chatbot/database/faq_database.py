"""
FAQ Database component for loading and managing FAQ data.
"""
import json
from dataclasses import dataclass
from typing import List, Optional
from pathlib import Path


@dataclass
class FAQEntry:
    """Represents a single FAQ entry with question and answer."""
    id: int
    question: str
    answer: str
    preprocessed_question: str = ""


class FAQLoadError(Exception):
    """Raised when FAQ data cannot be loaded or is invalid."""
    pass


class FAQDatabase:
    """Manages FAQ data loading, validation, and retrieval."""
    
    def __init__(self):
        """Initialize an empty FAQ database."""
        self._faqs: List[FAQEntry] = []
    
    def load_from_file(self, filepath: str) -> None:
        """
        Load FAQ data from a JSON file.
        
        Args:
            filepath: Path to the JSON file containing FAQ data
            
        Raises:
            FileNotFoundError: If the file doesn't exist
            FAQLoadError: If the file format is invalid or data is malformed
        """
        file_path = Path(filepath)
        
        # Check if file exists
        if not file_path.exists():
            raise FileNotFoundError(f"FAQ file not found: {filepath}")
        
        # Load and parse JSON
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except json.JSONDecodeError as e:
            raise FAQLoadError(f"Invalid JSON format in {filepath}: {e}")
        except Exception as e:
            raise FAQLoadError(f"Error reading file {filepath}: {e}")
        
        # Validate data structure
        if not isinstance(data, list):
            raise FAQLoadError(f"FAQ data must be a list, got {type(data).__name__}")
        
        # Parse and validate each FAQ entry
        self._faqs = []
        for idx, item in enumerate(data):
            if not isinstance(item, dict):
                raise FAQLoadError(f"FAQ entry at index {idx} must be a dictionary")
            
            # Validate required fields
            if 'id' not in item:
                raise FAQLoadError(f"FAQ entry at index {idx} missing 'id' field")
            if 'question' not in item:
                raise FAQLoadError(f"FAQ entry at index {idx} missing 'question' field")
            if 'answer' not in item:
                raise FAQLoadError(f"FAQ entry at index {idx} missing 'answer' field")
            
            # Validate non-empty question and answer
            question = str(item['question']).strip()
            answer = str(item['answer']).strip()
            
            if not question:
                raise FAQLoadError(f"FAQ entry at index {idx} has empty question")
            if not answer:
                raise FAQLoadError(f"FAQ entry at index {idx} has empty answer")
            
            # Create FAQ entry
            faq_entry = FAQEntry(
                id=int(item['id']),
                question=question,
                answer=answer
            )
            self._faqs.append(faq_entry)
    
    def get_all_questions(self) -> List[str]:
        """
        Get all FAQ questions.
        
        Returns:
            List of question strings
        """
        return [faq.question for faq in self._faqs]
    
    def get_answer(self, question_id: int) -> str:
        """
        Get the answer for a specific FAQ by ID.
        
        Args:
            question_id: The ID of the FAQ entry
            
        Returns:
            The answer string
            
        Raises:
            ValueError: If no FAQ with the given ID exists
        """
        for faq in self._faqs:
            if faq.id == question_id:
                return faq.answer
        raise ValueError(f"No FAQ found with id {question_id}")
    
    def get_faq_count(self) -> int:
        """
        Get the total number of FAQ entries.
        
        Returns:
            Number of FAQ entries
        """
        return len(self._faqs)
    
    def get_faq_by_id(self, question_id: int) -> Optional[FAQEntry]:
        """
        Get a complete FAQ entry by ID.
        
        Args:
            question_id: The ID of the FAQ entry
            
        Returns:
            FAQEntry if found, None otherwise
        """
        for faq in self._faqs:
            if faq.id == question_id:
                return faq
        return None
    
    def get_all_faqs(self) -> List[FAQEntry]:
        """
        Get all FAQ entries.
        
        Returns:
            List of all FAQEntry objects
        """
        return self._faqs.copy()
    
    def set_preprocessed_question(self, question_id: int, preprocessed: str) -> None:
        """
        Set the preprocessed version of a question.
        
        Args:
            question_id: The ID of the FAQ entry
            preprocessed: The preprocessed question text
            
        Raises:
            ValueError: If no FAQ with the given ID exists
        """
        for faq in self._faqs:
            if faq.id == question_id:
                faq.preprocessed_question = preprocessed
                return
        raise ValueError(f"No FAQ found with id {question_id}")
