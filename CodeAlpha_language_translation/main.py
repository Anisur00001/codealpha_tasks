"""
Main entry point for Language Translation Tool
Initializes all components and starts the application
"""

import sys
import logging
from config.config import get_config
from services.translation_service import TranslationService
from controller.translation_controller import TranslationController
from ui.translator_window import TranslatorWindow

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('translator.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)


def main():
    """
    Main application entry point
    Initializes all components and starts the GUI
    """
    try:
        logger.info("Starting Language Translation Tool")
        
        # Initialize configuration manager
        logger.info("Loading configuration...")
        config = get_config()
        config_data = config.load_config()
        
        # Get API key (optional for googletrans)
        api_key = config_data.get('api_key')
        if api_key:
            logger.info("API key found in configuration")
        else:
            logger.info("No API key configured, using googletrans library")
        
        # Get language map
        language_map = config_data.get('languages', {})
        logger.info(f"Loaded {len(language_map)} languages")
        
        # Initialize translation service
        logger.info("Initializing translation service...")
        translation_service = TranslationService(api_key=api_key)
        
        # Initialize controller (UI will be set later)
        logger.info("Initializing controller...")
        controller = TranslationController(translation_service)
        
        # Initialize UI
        logger.info("Initializing user interface...")
        ui = TranslatorWindow(controller, language_map)
        
        # Connect controller to UI
        controller.set_ui(ui)
        
        logger.info("Application initialized successfully")
        logger.info("Starting main loop...")
        
        # Start the application
        ui.run()
        
        logger.info("Application closed")
        
    except KeyboardInterrupt:
        logger.info("Application interrupted by user")
        sys.exit(0)
        
    except Exception as e:
        logger.error(f"Fatal error during startup: {e}", exc_info=True)
        print(f"\n❌ Error: Failed to start application")
        print(f"Details: {e}")
        print(f"\nPlease check the following:")
        print("1. All dependencies are installed (run: pip install -r requirements.txt)")
        print("2. Python version is 3.8 or higher")
        print("3. Check translator.log for detailed error information")
        sys.exit(1)


if __name__ == "__main__":
    main()
