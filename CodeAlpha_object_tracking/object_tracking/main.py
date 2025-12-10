"""Command-line interface and entry point for the application."""

import sys
import logging
from object_tracking.config import parse_args, create_config
from object_tracking.app import ObjectTrackingApp


def setup_logging(level=logging.INFO):
    """Set up logging configuration.
    
    Args:
        level: Logging level (default: INFO)
    """
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )


def main():
    """Main entry point for the object tracking application."""
    # Set up logging
    setup_logging()
    logger = logging.getLogger(__name__)
    
    print("=" * 60)
    print("Real-Time Object Detection and Tracking System")
    print("=" * 60)
    print()
    
    try:
        # Parse command-line arguments
        logger.info("Parsing command-line arguments")
        args = parse_args()
        
        # Load configuration from file if specified
        config_file = args.config if hasattr(args, 'config') else None
        
        # Create configuration
        try:
            logger.info(f"Creating configuration (config_file={config_file})")
            config = create_config(config_file=config_file, cli_args=args)
            logger.info("Configuration created successfully")
        except ValueError as e:
            logger.error(f"Configuration error: {e}")
            print(f"Configuration Error: {e}")
            print("\nPlease check your configuration and try again.")
            return 1
        
        # Display configuration
        print("Configuration:")
        print(f"  Video Source: {config.video_source}")
        print(f"  Detection Model: {config.model_type}")
        print(f"  Tracking Algorithm: {config.tracker_type}")
        print(f"  Confidence Threshold: {config.confidence_threshold}")
        print()
        
        # Create and run application
        try:
            logger.info("Creating application instance")
            with ObjectTrackingApp(config) as app:
                logger.info("Starting application")
                app.run()
            logger.info("Application completed successfully")
        except RuntimeError as e:
            logger.error(f"Runtime error: {e}")
            print(f"\nRuntime Error: {e}")
            print("\nPossible solutions:")
            print("  - Check that your video source is accessible")
            print("  - Ensure required model files are available")
            print("  - Verify that dependencies are installed correctly")
            return 1
        except KeyboardInterrupt:
            logger.info("Application interrupted by user")
            print("\n\nApplication interrupted by user")
            return 0
        
        logger.info("Application finished successfully")
        print("\nApplication finished successfully")
        return 0
        
    except Exception as e:
        logger.exception(f"Unexpected error: {e}")
        print(f"\nUnexpected Error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
