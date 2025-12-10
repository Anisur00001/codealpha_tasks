"""
Translation service for Language Translation Tool
Handles communication with Google Translate API
"""

from typing import Dict, Optional
from deep_translator import GoogleTranslator
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TranslationError(Exception):
    """Base exception for translation-related errors"""
    pass


class APIError(TranslationError):
    """API communication or response errors"""
    pass


class ValidationError(TranslationError):
    """Input validation errors"""
    pass


class TranslationService:
    """
    Service for translating text using Google Translate API
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the translation service
        
        Args:
            api_key: Optional API key for Google Cloud Translation API
                    (deep-translator library works without it)
        """
        self.api_key = api_key
        logger.info("Translation service initialized")
    
    def translate(self, text: str, source_lang: str, target_lang: str) -> str:
        """
        Perform translation from source language to target language
        
        Args:
            text: Text to translate
            source_lang: Source language code
            target_lang: Target language code
            
        Returns:
            Translated text
            
        Raises:
            ValidationError: If input validation fails
            APIError: If API communication fails
        """
        # Validate input
        if not text or not text.strip():
            raise ValidationError("Text cannot be empty")
        
        if not source_lang or not target_lang:
            raise ValidationError("Source and target languages must be specified")
        
        if source_lang == target_lang:
            raise ValidationError("Source and target languages must be different")
        
        try:
            # Make API request
            logger.info(f"Translating from {source_lang} to {target_lang}")
            translator = GoogleTranslator(source=source_lang, target=target_lang)
            translated_text = translator.translate(text)
            
            # Validate response
            if not translated_text or not translated_text.strip():
                raise APIError("API returned empty translation")
            
            logger.info("Translation successful")
            return translated_text
            
        except ValidationError:
            # Re-raise validation errors
            raise
        except AttributeError as e:
            # Handle malformed response
            logger.error(f"Malformed API response: {e}")
            raise APIError(f"Invalid response from translation API: {e}")
        except Exception as e:
            # Handle all other errors
            logger.error(f"Translation failed: {e}")
            error_msg = str(e).lower()
            
            # Provide specific error messages based on error type
            if 'network' in error_msg or 'connection' in error_msg:
                raise APIError("Network connection failed. Please check your internet connection.")
            elif 'timeout' in error_msg:
                raise APIError("Translation request timed out. Please try again.")
            elif 'rate' in error_msg or 'limit' in error_msg:
                raise APIError("API rate limit exceeded. Please wait a moment and try again.")
            elif 'authentication' in error_msg or 'auth' in error_msg:
                raise APIError("API authentication failed. Please check your credentials.")
            else:
                raise APIError(f"Translation failed: {e}")
    
    def get_supported_languages(self) -> Dict[str, str]:
        """
        Retrieve available languages from the API
        
        Returns:
            Dictionary mapping language codes to language names
        """
        try:
            # deep-translator has a built-in language list
            from deep_translator import GoogleTranslator
            langs = GoogleTranslator().get_supported_languages(as_dict=True)
            return langs
        except Exception as e:
            logger.error(f"Failed to retrieve languages: {e}")
            # Return a basic set of languages as fallback
            return {
                'en': 'english',
                'es': 'spanish',
                'fr': 'french',
                'de': 'german',
                'it': 'italian',
                'pt': 'portuguese',
                'zh-CN': 'chinese (simplified)',
                'zh-TW': 'chinese (traditional)',
                'ja': 'japanese',
                'ko': 'korean',
                'ar': 'arabic',
                'ru': 'russian',
                'hi': 'hindi',
            }
    
    def validate_language_code(self, lang_code: str) -> bool:
        """
        Validate if a language code is supported
        
        Args:
            lang_code: Language code to validate
            
        Returns:
            True if valid, False otherwise
        """
        if not lang_code:
            return False
        
        supported_languages = self.get_supported_languages()
        return lang_code.lower() in supported_languages
    
    def _make_api_request(self, payload: Dict) -> Dict:
        """
        Send request to the translation API
        
        Args:
            payload: Request payload containing text and language info
            
        Returns:
            API response dictionary
            
        Note:
            This method is a placeholder for future implementation
            with official Google Cloud Translation API
        """
        # This is handled by the googletrans library's translate method
        # Kept for interface compatibility with design document
        pass
    
    def _parse_api_response(self, response) -> str:
        """
        Extract translated text from API response
        
        Args:
            response: API response (string from deep-translator)
            
        Returns:
            Extracted translated text
            
        Raises:
            APIError: If response is invalid or missing translation
        """
        try:
            # deep-translator returns the translated text directly as a string
            if isinstance(response, str):
                translated_text = response
                
                # Validate that we got actual text
                if not translated_text or not translated_text.strip():
                    raise APIError("API returned empty translation")
                
                return translated_text
            else:
                raise APIError("Invalid response structure from API")
                
        except Exception as e:
            logger.error(f"Failed to parse response: {e}")
            raise APIError(f"Malformed API response: {e}")
