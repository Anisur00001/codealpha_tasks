"""Video source management for capturing frames from webcam or video files."""

import cv2
import numpy as np
from typing import Union, Tuple, Optional


class VideoSource:
    """Manages video input from webcams or video files.
    
    Attributes:
        source: Webcam device ID (int) or video file path (str)
        cap: OpenCV VideoCapture object
        _error_message: Error message if initialization failed
    """
    
    def __init__(self, source: Union[int, str]):
        """Initialize video source.
        
        Args:
            source: Webcam device ID (int) or video file path (str)
        """
        self.source = source
        self.cap: Optional[cv2.VideoCapture] = None
        self._error_message: Optional[str] = None
        
        try:
            self.cap = cv2.VideoCapture(source)
            
            if not self.cap.isOpened():
                if isinstance(source, int):
                    self._error_message = f"Failed to open webcam device {source}. Device may not exist or is in use."
                else:
                    self._error_message = f"Failed to open video file '{source}'. File may not exist or format is unsupported."
                self.cap = None
        except Exception as e:
            if isinstance(source, int):
                self._error_message = f"Error initializing webcam device {source}: {str(e)}"
            else:
                self._error_message = f"Error opening video file '{source}': {str(e)}"
            self.cap = None
    
    def is_opened(self) -> bool:
        """Check if video source is successfully opened.
        
        Returns:
            True if video source is opened, False otherwise
        """
        return self.cap is not None and self.cap.isOpened()
    
    def get_error_message(self) -> Optional[str]:
        """Get error message if initialization failed.
        
        Returns:
            Error message string or None if no error
        """
        return self._error_message
    
    def read_frame(self) -> Tuple[bool, Optional[np.ndarray]]:
        """Read a frame from the video source.
        
        Returns:
            Tuple of (success, frame) where:
                - success: True if frame was read successfully, False otherwise
                - frame: numpy array of shape (height, width, 3) with dtype uint8, or None if failed
        """
        if not self.is_opened():
            return False, None
        
        try:
            ret, frame = self.cap.read()
            
            if not ret:
                # End of stream or read error
                return False, None
            
            # Validate frame format
            if frame is None or frame.size == 0:
                return False, None
            
            # Ensure frame is in correct format (BGR, uint8)
            if frame.dtype != np.uint8:
                frame = frame.astype(np.uint8)
            
            # Ensure frame has 3 channels
            if len(frame.shape) == 2:
                # Grayscale - convert to BGR
                frame = cv2.cvtColor(frame, cv2.COLOR_GRAY2BGR)
            elif len(frame.shape) == 3 and frame.shape[2] == 4:
                # RGBA - convert to BGR
                frame = cv2.cvtColor(frame, cv2.COLOR_RGBA2BGR)
            
            return True, frame
            
        except Exception as e:
            self._error_message = f"Error reading frame: {str(e)}"
            return False, None
    
    def get_fps(self) -> float:
        """Get the frames per second of the video source.
        
        Returns:
            FPS value, or 30.0 as default if unable to determine
        """
        if not self.is_opened():
            return 30.0
        
        try:
            fps = self.cap.get(cv2.CAP_PROP_FPS)
            # Some sources return 0 or invalid FPS
            if fps <= 0 or fps > 1000:
                return 30.0
            return fps
        except Exception:
            return 30.0
    
    def get_frame_count(self) -> int:
        """Get total number of frames (for video files).
        
        Returns:
            Total frame count, or 0 if unable to determine (e.g., webcam)
        """
        if not self.is_opened():
            return 0
        
        try:
            count = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
            return max(0, count)
        except Exception:
            return 0
    
    def get_frame_dimensions(self) -> Tuple[int, int]:
        """Get frame width and height.
        
        Returns:
            Tuple of (width, height), or (0, 0) if unable to determine
        """
        if not self.is_opened():
            return 0, 0
        
        try:
            width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            return width, height
        except Exception:
            return 0, 0
    
    def release(self) -> None:
        """Release the video source and free resources."""
        if self.cap is not None:
            try:
                self.cap.release()
            except Exception:
                pass
            finally:
                self.cap = None
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit - ensures resources are released."""
        self.release()
        return False
    
    def __del__(self):
        """Destructor - ensures resources are released."""
        self.release()
