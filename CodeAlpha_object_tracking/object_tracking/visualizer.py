"""Visualization of detected and tracked objects with bounding boxes and labels."""

import cv2
import numpy as np
from typing import List, Tuple
from object_tracking.tracker import TrackedObject


class Visualizer:
    """Visualizes detected and tracked objects with bounding boxes, labels, and tracking IDs."""
    
    # Color palette for different object classes (BGR format for OpenCV)
    COLORS = [
        (255, 0, 0),      # Blue
        (0, 255, 0),      # Green
        (0, 0, 255),      # Red
        (255, 255, 0),    # Cyan
        (255, 0, 255),    # Magenta
        (0, 255, 255),    # Yellow
        (128, 0, 128),    # Purple
        (255, 165, 0),    # Orange
        (0, 128, 128),    # Teal
        (128, 128, 0),    # Olive
    ]
    
    def __init__(self, font_scale: float = 0.6, thickness: int = 2):
        """Initialize visualizer.
        
        Args:
            font_scale: Scale factor for text size
            thickness: Thickness of bounding box lines
        """
        self.font_scale = font_scale
        self.thickness = thickness
        self.font = cv2.FONT_HERSHEY_SIMPLEX
    
    def draw_detections(self, frame: np.ndarray, tracked_objects: List[TrackedObject]) -> np.ndarray:
        """Draw bounding boxes, labels, and tracking IDs on frame.
        
        Args:
            frame: Input frame as numpy array (height, width, 3)
            tracked_objects: List of TrackedObject to visualize
            
        Returns:
            Frame with visualizations drawn
        """
        if frame is None or frame.size == 0:
            return frame
        
        # Create a copy to avoid modifying original
        vis_frame = frame.copy()
        
        for obj in tracked_objects:
            # Get bounding box coordinates
            x1, y1, x2, y2 = obj.detection.bbox
            
            # Choose color based on class_id
            color = self._get_color(obj.detection.class_id)
            
            # Draw bounding box
            cv2.rectangle(vis_frame, (x1, y1), (x2, y2), color, self.thickness)
            
            # Prepare label text
            label = f"ID:{obj.track_id} {obj.detection.class_name}"
            confidence_text = f"{obj.detection.confidence:.2f}"
            full_label = f"{label} {confidence_text}"
            
            # Get text size for background rectangle
            (text_width, text_height), baseline = cv2.getTextSize(
                full_label, self.font, self.font_scale, self.thickness
            )
            
            # Draw background rectangle for text
            text_x = x1
            text_y = y1 - 10
            
            # Ensure text stays within frame bounds
            if text_y < text_height + 10:
                text_y = y1 + text_height + 10
            
            # Draw filled rectangle as background
            cv2.rectangle(
                vis_frame,
                (text_x, text_y - text_height - baseline),
                (text_x + text_width, text_y + baseline),
                color,
                -1  # Filled rectangle
            )
            
            # Draw text on top of background
            cv2.putText(
                vis_frame,
                full_label,
                (text_x, text_y),
                self.font,
                self.font_scale,
                (255, 255, 255),  # White text
                self.thickness,
                cv2.LINE_AA
            )
        
        return vis_frame
    
    def draw_fps(self, frame: np.ndarray, fps: float) -> np.ndarray:
        """Draw FPS information on frame.
        
        Args:
            frame: Input frame as numpy array (height, width, 3)
            fps: Frames per second value
            
        Returns:
            Frame with FPS text drawn
        """
        if frame is None or frame.size == 0:
            return frame
        
        # Create a copy to avoid modifying original
        vis_frame = frame.copy()
        
        # Prepare FPS text
        fps_text = f"FPS: {fps:.1f}"
        
        # Get text size
        (text_width, text_height), baseline = cv2.getTextSize(
            fps_text, self.font, self.font_scale, self.thickness
        )
        
        # Position in top-right corner
        frame_height, frame_width = frame.shape[:2]
        text_x = frame_width - text_width - 10
        text_y = text_height + 10
        
        # Draw background rectangle
        cv2.rectangle(
            vis_frame,
            (text_x - 5, text_y - text_height - baseline - 5),
            (text_x + text_width + 5, text_y + baseline + 5),
            (0, 0, 0),  # Black background
            -1
        )
        
        # Draw FPS text
        cv2.putText(
            vis_frame,
            fps_text,
            (text_x, text_y),
            self.font,
            self.font_scale,
            (0, 255, 0),  # Green text
            self.thickness,
            cv2.LINE_AA
        )
        
        return vis_frame
    
    def _get_color(self, class_id: int) -> Tuple[int, int, int]:
        """Get color for a given class ID.
        
        Args:
            class_id: Integer class ID
            
        Returns:
            BGR color tuple
        """
        return self.COLORS[class_id % len(self.COLORS)]
