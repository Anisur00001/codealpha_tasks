"""
Text-to-Speech utility for Language Translation Tool
Handles converting text to speech and audio playback
"""

import logging
from typing import Optional

logger = logging.getLogger(__name__)


class FeatureError(Exception):
    """Optional feature errors (clipboard, TTS)"""
    pass


class TTSEngine:
    """Text-to-Speech engine wrapper"""
    
    def __init__(self):
        """Initialize the TTS engine"""
        self.engine = None
        self._initialize_engine()
    
    def _initialize_engine(self):
        """Initialize pyttsx3 engine"""
        try:
            import pyttsx3
            self.engine = pyttsx3.init()
            logger.info("TTS engine initialized successfully")
        except ImportError:
            logger.error("pyttsx3 module not available")
            self.engine = None
        except Exception as e:
            logger.error(f"Failed to initialize TTS engine: {e}")
            self.engine = None
    
    def speak(self, text: str, language: Optional[str] = None) -> bool:
        """
        Convert text to speech and play it
        
        Args:
            text: Text to convert to speech
            language: Language code for speech (optional)
            
        Returns:
            True if successful, False otherwise
            
        Raises:
            FeatureError: If TTS operation fails
        """
        if not text or not text.strip():
            logger.warning("Attempted to speak empty text")
            return False
        
        if self.engine is None:
            raise FeatureError(
                "Text-to-speech feature is not available. "
                "Please install pyttsx3: pip install pyttsx3"
            )
        
        try:
            # Set voice properties if needed
            if language:
                self._set_language(language)
            
            # Speak the text
            self.engine.say(text)
            self.engine.runAndWait()
            
            logger.info("Text-to-speech completed successfully")
            return True
            
        except Exception as e:
            logger.error(f"Text-to-speech failed: {e}")
            raise FeatureError(f"Text-to-speech failed: {e}")
    
    def _set_language(self, language: str):
        """
        Set the voice language for TTS
        
        Args:
            language: Language code
            
        Note:
            Language support depends on system voices available
        """
        try:
            # Get available voices
            voices = self.engine.getProperty('voices')
            
            # Try to find a voice matching the language
            # This is a simplified approach - actual voice selection
            # would need more sophisticated language matching
            for voice in voices:
                if language.lower() in voice.id.lower() or \
                   language.lower() in voice.name.lower():
                    self.engine.setProperty('voice', voice.id)
                    logger.info(f"Set voice to {voice.name}")
                    return
            
            # If no matching voice found, use default
            logger.warning(f"No voice found for language {language}, using default")
            
        except Exception as e:
            logger.warning(f"Failed to set language: {e}")
    
    def stop(self):
        """
        Stop current playback
        
        Returns:
            True if successful, False otherwise
        """
        if self.engine is None:
            return False
        
        try:
            self.engine.stop()
            logger.info("TTS playback stopped")
            return True
        except Exception as e:
            logger.error(f"Failed to stop TTS: {e}")
            return False
    
    def set_rate(self, rate: int):
        """
        Set speech rate
        
        Args:
            rate: Speech rate (words per minute)
        """
        if self.engine:
            try:
                self.engine.setProperty('rate', rate)
            except Exception as e:
                logger.warning(f"Failed to set rate: {e}")
    
    def set_volume(self, volume: float):
        """
        Set speech volume
        
        Args:
            volume: Volume level (0.0 to 1.0)
        """
        if self.engine:
            try:
                self.engine.setProperty('volume', volume)
            except Exception as e:
                logger.warning(f"Failed to set volume: {e}")


# Global TTS engine instance
_tts_instance = None


def get_tts_engine() -> TTSEngine:
    """
    Get the global TTS engine instance (singleton pattern)
    
    Returns:
        TTSEngine instance
    """
    global _tts_instance
    if _tts_instance is None:
        _tts_instance = TTSEngine()
    return _tts_instance


def speak(text: str, language: Optional[str] = None) -> bool:
    """
    Convenience function to speak text
    
    Args:
        text: Text to speak
        language: Optional language code
        
    Returns:
        True if successful, False otherwise
    """
    engine = get_tts_engine()
    return engine.speak(text, language)


def stop():
    """
    Convenience function to stop playback
    
    Returns:
        True if successful, False otherwise
    """
    engine = get_tts_engine()
    return engine.stop()
