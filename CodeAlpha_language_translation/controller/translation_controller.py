"""
Application controller for Language Translation Tool
Coordinates between UI, translation service, and utility services
"""

import logging
import threading
from typing import Optional
from services.translation_service import TranslationService, APIError, ValidationError
from utils.clipboard_util import copy_to_clipboard, FeatureError as ClipboardError
from utils.tts_util import speak, FeatureError as TTSError

logger = logging.getLogger(__name__)


class TranslationController:
    """
    Controller that manages the translation workflow and coordinates
    between UI and service layers
    """
    
    def __init__(self, translation_service: TranslationService, ui=None):
        """
        Initialize the controller with service dependencies
        
        Args:
            translation_service: Translation service instance
            ui: User interface instance (optional, can be set later)
        """
        self.translation_service = translation_service
        self.ui = ui
        self.current_translation = ""
        self.current_source_lang = ""
        self.current_target_lang = ""
        self.translation_thread = None
        self.is_translating = False
        logger.info("Translation controller initialized")
    
    def set_ui(self, ui):
        """
        Set the UI reference after initialization
        
        Args:
            ui: User interface instance
        """
        self.ui = ui
    
    def handle_translate_request(self):
        """
        Process translation button click
        Validates input, calls translation service in a separate thread, and updates UI
        """
        if not self.ui:
            logger.error("UI not set")
            return
        
        # Prevent multiple simultaneous translations
        if self.is_translating:
            self.ui.show_status("Translation in progress...")
            return
        
        try:
            # Get input from UI
            text = self.ui.get_input_text()
            source_lang = self.ui.get_source_language()
            target_lang = self.ui.get_target_language()
            
            # Validate input
            if not self.validate_input(text, source_lang, target_lang):
                return
            
            # Show status and disable translate button
            self.ui.show_status("Translating...")
            self.is_translating = True
            
            # Perform translation in a separate thread
            self.translation_thread = threading.Thread(
                target=self._perform_translation_async,
                args=(text, source_lang, target_lang),
                daemon=True
            )
            self.translation_thread.start()
            
        except Exception as e:
            logger.error(f"Unexpected error starting translation: {e}")
            self.is_translating = False
            self.on_translation_error(e)
    
    def _perform_translation_async(self, text: str, source_lang: str, target_lang: str):
        """
        Perform translation in a background thread
        
        Args:
            text: Text to translate
            source_lang: Source language code
            target_lang: Target language code
        """
        try:
            # Perform translation
            translated_text = self.translation_service.translate(
                text, source_lang, target_lang
            )
            
            # Schedule UI update on main thread
            if self.ui and hasattr(self.ui, 'root'):
                self.ui.root.after(0, self._on_translation_complete, 
                                   translated_text, source_lang, target_lang, None)
            
        except ValidationError as e:
            if self.ui and hasattr(self.ui, 'root'):
                self.ui.root.after(0, self._on_translation_complete, 
                                   None, source_lang, target_lang, e)
        except APIError as e:
            if self.ui and hasattr(self.ui, 'root'):
                self.ui.root.after(0, self._on_translation_complete, 
                                   None, source_lang, target_lang, e)
        except Exception as e:
            logger.error(f"Unexpected error during translation: {e}")
            if self.ui and hasattr(self.ui, 'root'):
                self.ui.root.after(0, self._on_translation_complete, 
                                   None, source_lang, target_lang, e)
    
    def _on_translation_complete(self, translated_text: Optional[str], 
                                 source_lang: str, target_lang: str, 
                                 error: Optional[Exception]):
        """
        Handle translation completion (called on main thread)
        
        Args:
            translated_text: The translated text (None if error)
            source_lang: Source language code
            target_lang: Target language code
            error: Exception if translation failed, None otherwise
        """
        self.is_translating = False
        
        if error:
            self.on_translation_error(error)
        elif translated_text:
            self.on_translation_success(translated_text, source_lang, target_lang)
    
    def validate_input(self, text: str, source_lang: str, target_lang: str) -> bool:
        """
        Validate translation request input
        
        Args:
            text: Input text to translate
            source_lang: Source language code
            target_lang: Target language code
            
        Returns:
            True if valid, False otherwise
        """
        # Check for empty text
        if not text or not text.strip():
            self.ui.show_error("Please enter text to translate")
            return False
        
        # Check for missing language selections
        if not source_lang:
            self.ui.show_error("Please select a source language")
            return False
        
        if not target_lang:
            self.ui.show_error("Please select a target language")
            return False
        
        # Check for identical languages
        if source_lang == target_lang:
            self.ui.show_error("Source and target languages must be different")
            return False
        
        return True
    
    def on_translation_success(self, translated_text: str, source_lang: str, target_lang: str):
        """
        Handle successful translation
        
        Args:
            translated_text: The translated text
            source_lang: Source language code
            target_lang: Target language code
        """
        # Store current translation
        self.current_translation = translated_text
        self.current_source_lang = source_lang
        self.current_target_lang = target_lang
        
        # Update UI
        self.ui.set_output_text(translated_text)
        self.ui.show_status("Translation complete")
        
        # Enable optional features
        self.ui.enable_copy_button()
        self.ui.enable_tts_button()
        
        logger.info("Translation successful")
    
    def on_translation_error(self, error: Exception):
        """
        Handle translation errors
        
        Args:
            error: The exception that occurred
        """
        error_message = str(error)
        
        # Display user-friendly error message
        self.ui.show_error(f"Translation failed: {error_message}")
        logger.error(f"Translation error: {error_message}")
    
    def handle_copy_request(self):
        """
        Process copy button click
        Copies current translation to clipboard
        """
        if not self.current_translation:
            if self.ui:
                self.ui.show_error("No translation to copy")
            return
        
        try:
            # Copy to clipboard
            success = copy_to_clipboard(self.current_translation)
            
            if success and self.ui:
                self.ui.show_status("Copied to clipboard")
                logger.info("Translation copied to clipboard")
                
        except ClipboardError as e:
            if self.ui:
                self.ui.show_error(f"Copy failed: {str(e)}")
            logger.error(f"Clipboard error: {e}")
        except Exception as e:
            if self.ui:
                self.ui.show_error(f"Copy failed: {str(e)}")
            logger.error(f"Unexpected clipboard error: {e}")
    
    def handle_tts_request(self):
        """
        Process text-to-speech button click
        Converts current translation to speech
        """
        if not self.current_translation:
            if self.ui:
                self.ui.show_error("No translation to speak")
            return
        
        try:
            # Show status
            if self.ui:
                self.ui.show_status("Speaking...")
            
            # Speak the translation using target language
            success = speak(self.current_translation, self.current_target_lang)
            
            if success and self.ui:
                self.ui.show_status("Speech complete")
                logger.info("Text-to-speech completed")
                
        except TTSError as e:
            if self.ui:
                self.ui.show_error(f"Text-to-speech failed: {str(e)}")
            logger.error(f"TTS error: {e}")
        except Exception as e:
            if self.ui:
                self.ui.show_error(f"Text-to-speech failed: {str(e)}")
            logger.error(f"Unexpected TTS error: {e}")
    
    def get_current_translation(self) -> str:
        """
        Get the current translation text
        
        Returns:
            Current translation or empty string
        """
        return self.current_translation
    
    def clear_translation(self):
        """Clear the current translation"""
        self.current_translation = ""
        self.current_source_lang = ""
        self.current_target_lang = ""
        
        if self.ui:
            self.ui.set_output_text("")
