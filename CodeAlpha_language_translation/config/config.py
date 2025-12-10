"""
Configuration management for Language Translation Tool
Handles loading configuration from environment variables and provides language mappings
"""

import os
from typing import Dict, Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Configuration manager for the translation tool"""
    
    # Language code mappings: code -> name
    LANGUAGE_MAP = {
        'en': 'English',
        'es': 'Spanish',
        'fr': 'French',
        'de': 'German',
        'it': 'Italian',
        'pt': 'Portuguese',
        'zh-cn': 'Chinese (Simplified)',
        'zh-tw': 'Chinese (Traditional)',
        'ja': 'Japanese',
        'ko': 'Korean',
        'ar': 'Arabic',
        'ru': 'Russian',
        'hi': 'Hindi',
        'nl': 'Dutch',
        'pl': 'Polish',
        'tr': 'Turkish',
        'vi': 'Vietnamese',
        'th': 'Thai',
        'id': 'Indonesian',
        'sv': 'Swedish',
    }
    
    def __init__(self):
        """Initialize configuration"""
        self._api_key = None
        self._max_text_length = None
        self._request_timeout = None
    
    def load_config(self) -> Dict[str, any]:
        """
        Load configuration from environment variables or config file
        
        Returns:
            Dict containing configuration settings
        """
        config = {
            'api_key': self.get_api_key(),
            'max_text_length': self.get_max_text_length(),
            'request_timeout': self.get_request_timeout(),
            'languages': self.get_language_map(),
        }
        return config
    
    def get_api_key(self) -> Optional[str]:
        """
        Retrieve API key from environment variables
        
        Returns:
            API key string or None if not set
        """
        if self._api_key is None:
            self._api_key = os.getenv('GOOGLE_TRANSLATE_API_KEY', '')
        return self._api_key if self._api_key else None
    
    def get_max_text_length(self) -> int:
        """
        Get maximum allowed text length for translation
        
        Returns:
            Maximum text length (default: 5000)
        """
        if self._max_text_length is None:
            try:
                self._max_text_length = int(os.getenv('MAX_TEXT_LENGTH', '5000'))
            except ValueError:
                self._max_text_length = 5000
        return self._max_text_length
    
    def get_request_timeout(self) -> int:
        """
        Get request timeout in seconds
        
        Returns:
            Timeout in seconds (default: 10)
        """
        if self._request_timeout is None:
            try:
                self._request_timeout = int(os.getenv('REQUEST_TIMEOUT', '10'))
            except ValueError:
                self._request_timeout = 10
        return self._request_timeout
    
    def get_language_map(self) -> Dict[str, str]:
        """
        Get mapping of language codes to language names
        
        Returns:
            Dictionary mapping language codes to names
        """
        return self.LANGUAGE_MAP.copy()
    
    def get_language_codes(self) -> list:
        """
        Get list of supported language codes
        
        Returns:
            List of language codes
        """
        return list(self.LANGUAGE_MAP.keys())
    
    def get_language_name(self, code: str) -> Optional[str]:
        """
        Get language name for a given code
        
        Args:
            code: Language code
            
        Returns:
            Language name or None if code not found
        """
        return self.LANGUAGE_MAP.get(code)
    
    def is_valid_language_code(self, code: str) -> bool:
        """
        Check if a language code is valid
        
        Args:
            code: Language code to validate
            
        Returns:
            True if valid, False otherwise
        """
        return code in self.LANGUAGE_MAP


# Global configuration instance
_config_instance = None


def get_config() -> Config:
    """
    Get the global configuration instance (singleton pattern)
    
    Returns:
        Config instance
    """
    global _config_instance
    if _config_instance is None:
        _config_instance = Config()
    return _config_instance
