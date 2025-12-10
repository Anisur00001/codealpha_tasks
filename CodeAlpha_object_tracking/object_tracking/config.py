"""Configuration management for the object tracking system."""

import argparse
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Union, Optional, Dict, Any
import yaml


@dataclass
class Config:
    """Configuration for the object tracking application.
    
    Attributes:
        video_source: Webcam device ID (int) or video file path (str)
        model_type: Detection model type ("yolo" or "faster_rcnn")
        tracker_type: Tracking algorithm type ("sort" or "deep_sort")
        confidence_threshold: Minimum confidence score for detections (0.0 to 1.0)
        display_window_name: Name of the display window
        model_path: Optional path to custom model weights
    """
    video_source: Union[int, str] = 0
    model_type: str = "yolo"
    tracker_type: str = "sort"
    confidence_threshold: float = 0.5
    display_window_name: str = "Object Tracking"
    model_path: Optional[str] = None

    def validate(self) -> tuple[bool, Optional[str]]:
        """Validate configuration parameters.
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        # Validate model type
        valid_models = ["yolo", "faster_rcnn"]
        if self.model_type not in valid_models:
            return False, f"Invalid model_type '{self.model_type}'. Must be one of {valid_models}"
        
        # Validate tracker type
        valid_trackers = ["sort", "deep_sort"]
        if self.tracker_type not in valid_trackers:
            return False, f"Invalid tracker_type '{self.tracker_type}'. Must be one of {valid_trackers}"
        
        # Validate confidence threshold
        if not 0.0 <= self.confidence_threshold <= 1.0:
            return False, f"Invalid confidence_threshold {self.confidence_threshold}. Must be between 0.0 and 1.0"
        
        # Validate video source
        if isinstance(self.video_source, str):
            if not os.path.exists(self.video_source):
                return False, f"Video file not found: {self.video_source}"
        elif isinstance(self.video_source, int):
            if self.video_source < 0:
                return False, f"Invalid webcam device ID {self.video_source}. Must be non-negative"
        else:
            return False, f"Invalid video_source type. Must be int or str, got {type(self.video_source)}"
        
        # Validate model path if provided
        if self.model_path is not None and not os.path.exists(self.model_path):
            return False, f"Model file not found: {self.model_path}"
        
        return True, None


def load_config_from_file(config_path: Union[str, Path]) -> Dict[str, Any]:
    """Load configuration from a YAML or JSON file.
    
    Args:
        config_path: Path to the configuration file
        
    Returns:
        Dictionary of configuration parameters
        
    Raises:
        FileNotFoundError: If config file doesn't exist
        ValueError: If config file format is invalid
    """
    config_path = Path(config_path)
    
    if not config_path.exists():
        raise FileNotFoundError(f"Configuration file not found: {config_path}")
    
    try:
        with open(config_path, 'r') as f:
            config_dict = yaml.safe_load(f)
            
        if config_dict is None:
            config_dict = {}
            
        return config_dict
    except yaml.YAMLError as e:
        raise ValueError(f"Invalid YAML format in config file: {e}")
    except Exception as e:
        raise ValueError(f"Error reading config file: {e}")


def parse_args(args: Optional[list] = None) -> argparse.Namespace:
    """Parse command-line arguments.
    
    Args:
        args: Optional list of arguments (for testing). If None, uses sys.argv
        
    Returns:
        Parsed arguments namespace
    """
    parser = argparse.ArgumentParser(
        description="Real-time object detection and tracking system",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Use webcam with default settings
  python -m object_tracking.main
  
  # Use video file with YOLO and Deep SORT
  python -m object_tracking.main --source video.mp4 --model yolo --tracker deep_sort
  
  # Load configuration from file
  python -m object_tracking.main --config config.yaml
  
  # Override config file settings
  python -m object_tracking.main --config config.yaml --confidence 0.7
        """
    )
    
    parser.add_argument(
        '--config', '-c',
        type=str,
        help='Path to configuration file (YAML)'
    )
    
    parser.add_argument(
        '--source', '-s',
        type=str,
        help='Video source: webcam device ID (e.g., 0) or video file path'
    )
    
    parser.add_argument(
        '--model', '-m',
        type=str,
        choices=['yolo', 'faster_rcnn'],
        help='Detection model type'
    )
    
    parser.add_argument(
        '--tracker', '-t',
        type=str,
        choices=['sort', 'deep_sort'],
        help='Tracking algorithm type'
    )
    
    parser.add_argument(
        '--confidence',
        type=float,
        help='Confidence threshold for detections (0.0 to 1.0)'
    )
    
    parser.add_argument(
        '--model-path',
        type=str,
        help='Path to custom model weights'
    )
    
    parser.add_argument(
        '--window-name',
        type=str,
        help='Display window name'
    )
    
    return parser.parse_args(args)


def create_config(config_file: Optional[str] = None, 
                  cli_args: Optional[argparse.Namespace] = None) -> Config:
    """Create configuration by merging file config and CLI arguments.
    
    Priority: CLI arguments > config file > defaults
    
    Args:
        config_file: Optional path to configuration file
        cli_args: Optional parsed command-line arguments
        
    Returns:
        Config object with merged settings
        
    Raises:
        ValueError: If configuration is invalid
    """
    # Start with default config
    config_dict = {}
    
    # Load from file if provided
    if config_file:
        try:
            file_config = load_config_from_file(config_file)
            config_dict.update(file_config)
        except (FileNotFoundError, ValueError) as e:
            raise ValueError(f"Error loading config file: {e}")
    
    # Override with CLI arguments if provided
    if cli_args:
        if cli_args.source is not None:
            # Try to parse as int (webcam ID), otherwise treat as string (file path)
            try:
                config_dict['video_source'] = int(cli_args.source)
            except ValueError:
                config_dict['video_source'] = cli_args.source
        
        if cli_args.model is not None:
            config_dict['model_type'] = cli_args.model
        
        if cli_args.tracker is not None:
            config_dict['tracker_type'] = cli_args.tracker
        
        if cli_args.confidence is not None:
            config_dict['confidence_threshold'] = cli_args.confidence
        
        if cli_args.model_path is not None:
            config_dict['model_path'] = cli_args.model_path
        
        if cli_args.window_name is not None:
            config_dict['display_window_name'] = cli_args.window_name
    
    # Create Config object
    config = Config(**config_dict)
    
    # Validate configuration
    is_valid, error_msg = config.validate()
    if not is_valid:
        raise ValueError(f"Invalid configuration: {error_msg}")
    
    return config
