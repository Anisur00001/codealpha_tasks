"""
Clipboard utility for Language Translation Tool
Handles copying text to system clipboard
"""

import logging

logger = logging.getLogger(__name__)


class FeatureError(Exception):
    """Optional feature errors (clipboard, TTS)"""
    pass


def copy_to_clipboard(text: str) -> bool:
    """
    Copy text to system clipboard
    
    Args:
        text: Text to copy to clipboard
        
    Returns:
        True if successful, False otherwise
        
    Raises:
        FeatureError: If clipboard operation fails
    """
    if not text:
        logger.warning("Attempted to copy empty text to clipboard")
        return False
    
    try:
        import pyperclip
        pyperclip.copy(text)
        logger.info("Text copied to clipboard successfully")
        return True
        
    except ImportError:
        logger.error("pyperclip module not available")
        raise FeatureError(
            "Clipboard feature is not available. "
            "Please install pyperclip: pip install pyperclip"
        )
    except Exception as e:
        logger.error(f"Failed to copy to clipboard: {e}")
        raise FeatureError(f"Failed to copy to clipboard: {e}")


def get_clipboard_content() -> str:
    """
    Get current clipboard content (for testing purposes)
    
    Returns:
        Current clipboard text
        
    Raises:
        FeatureError: If clipboard operation fails
    """
    try:
        import pyperclip
        return pyperclip.paste()
        
    except ImportError:
        raise FeatureError("Clipboard feature is not available")
    except Exception as e:
        raise FeatureError(f"Failed to read clipboard: {e}")
