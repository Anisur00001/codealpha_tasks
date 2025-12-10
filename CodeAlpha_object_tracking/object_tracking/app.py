"""Main application controller for the object tracking system."""

import cv2
import time
import logging
from typing import Optional

from object_tracking.config import Config
from object_tracking.video_source import VideoSource
from object_tracking.detector import ObjectDetector, YOLODetector, FasterRCNNDetector
from object_tracking.tracker import ObjectTracker, SORTTracker, DeepSORTTracker
from object_tracking.visualizer import Visualizer

# Set up logging
logger = logging.getLogger(__name__)


class ObjectTrackingApp:
    """Main application controller that orchestrates the object tracking pipeline."""
    
    def __init__(self, config: Config):
        """Initialize the application with configuration.
        
        Args:
            config: Configuration object with all settings
        """
        self.config = config
        self.video_source: Optional[VideoSource] = None
        self.detector: Optional[ObjectDetector] = None
        self.tracker: Optional[ObjectTracker] = None
        self.visualizer: Visualizer = Visualizer()
        self.running = False
        
        # Initialize components
        self._initialize_components()
    
    def _initialize_components(self):
        """Initialize all components based on configuration."""
        try:
            # Initialize video source
            logger.info(f"Initializing video source: {self.config.video_source}")
            print(f"Initializing video source: {self.config.video_source}")
            self.video_source = VideoSource(self.config.video_source)
            
            if not self.video_source.is_opened():
                error_msg = self.video_source.get_error_message()
                logger.error(f"Failed to open video source: {error_msg}")
                raise RuntimeError(f"Failed to open video source: {error_msg}")
            
            logger.info("Video source opened successfully")
            print(f"Video source opened successfully")
            
            # Initialize detector
            logger.info(f"Initializing {self.config.model_type} detector with confidence threshold {self.config.confidence_threshold}")
            print(f"Initializing {self.config.model_type} detector...")
            
            if self.config.model_type == "yolo":
                model_path = self.config.model_path or "yolov8n.pt"
                logger.debug(f"Loading YOLO model from: {model_path}")
                self.detector = YOLODetector(
                    model_path=model_path,
                    confidence_threshold=self.config.confidence_threshold
                )
            elif self.config.model_type == "faster_rcnn":
                logger.debug("Loading Faster R-CNN model")
                self.detector = FasterRCNNDetector(
                    confidence_threshold=self.config.confidence_threshold,
                    use_gpu=True
                )
            else:
                logger.error(f"Unknown model type: {self.config.model_type}")
                raise ValueError(f"Unknown model type: {self.config.model_type}")
            
            logger.info("Detector initialized successfully")
            print(f"Detector initialized successfully")
            
            # Initialize tracker
            logger.info(f"Initializing {self.config.tracker_type} tracker")
            print(f"Initializing {self.config.tracker_type} tracker...")
            
            if self.config.tracker_type == "sort":
                self.tracker = SORTTracker(max_age=30, min_hits=3, iou_threshold=0.3)
            elif self.config.tracker_type == "deep_sort":
                self.tracker = DeepSORTTracker(max_age=30, n_init=3, max_iou_distance=0.7)
            else:
                logger.error(f"Unknown tracker type: {self.config.tracker_type}")
                raise ValueError(f"Unknown tracker type: {self.config.tracker_type}")
            
            logger.info("Tracker initialized successfully")
            print(f"Tracker initialized successfully")
            logger.info("Application ready!")
            print(f"Application ready!")
            
        except Exception as e:
            logger.exception(f"Error during component initialization: {e}")
            raise
    
    def run(self):
        """Run the main processing loop."""
        self.running = True
        
        # FPS calculation variables
        fps = 0.0
        frame_count = 0
        start_time = time.time()
        
        logger.info("Starting object tracking loop")
        print(f"\nStarting object tracking...")
        print(f"Press 'q' to quit\n")
        
        try:
            while self.running:
                # Read frame from video source
                success, frame = self.video_source.read_frame()
                
                if not success or frame is None:
                    logger.info("End of video stream reached")
                    print("End of video stream or read error")
                    break
                
                # Detect objects
                try:
                    detections = self.detector.detect(frame)
                    logger.debug(f"Frame {frame_count}: Detected {len(detections)} objects")
                except Exception as e:
                    logger.error(f"Error during detection on frame {frame_count}: {e}")
                    detections = []
                
                # Track objects
                try:
                    tracked_objects = self.tracker.update(detections)
                    logger.debug(f"Frame {frame_count}: Tracking {len(tracked_objects)} objects")
                except Exception as e:
                    logger.error(f"Error during tracking on frame {frame_count}: {e}")
                    tracked_objects = []
                
                # Visualize results
                try:
                    vis_frame = self.visualizer.draw_detections(frame, tracked_objects)
                    vis_frame = self.visualizer.draw_fps(vis_frame, fps)
                except Exception as e:
                    logger.error(f"Error during visualization on frame {frame_count}: {e}")
                    vis_frame = frame
                
                # Display frame
                try:
                    cv2.imshow(self.config.display_window_name, vis_frame)
                except Exception as e:
                    logger.error(f"Error displaying frame: {e}")
                
                # Calculate FPS
                frame_count += 1
                if frame_count % 10 == 0:
                    elapsed_time = time.time() - start_time
                    fps = frame_count / elapsed_time if elapsed_time > 0 else 0.0
                    logger.debug(f"Current FPS: {fps:.2f}")
                
                # Log performance metrics every 100 frames
                if frame_count % 100 == 0:
                    logger.info(f"Processed {frame_count} frames, FPS: {fps:.2f}")
                
                # Handle keyboard input
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    logger.info("User requested quit")
                    print("\nQuitting...")
                    break
            
            # Print final statistics
            total_time = time.time() - start_time
            avg_fps = frame_count / total_time if total_time > 0 else 0.0
            logger.info(f"Processing complete: {frame_count} frames in {total_time:.2f}s, avg FPS: {avg_fps:.2f}")
            print(f"\nProcessed {frame_count} frames in {total_time:.2f} seconds")
            print(f"Average FPS: {avg_fps:.2f}")
            
        except KeyboardInterrupt:
            logger.info("Processing interrupted by user")
            print("\n\nInterrupted by user")
        except Exception as e:
            logger.exception(f"Error during processing: {e}")
            print(f"\nError during processing: {e}")
            raise
        finally:
            self.stop()
    
    def stop(self):
        """Stop the application and release all resources."""
        logger.info("Stopping application and releasing resources")
        self.running = False
        
        # Release video source
        if self.video_source is not None:
            try:
                self.video_source.release()
                logger.info("Video source released")
                print("Video source released")
            except Exception as e:
                logger.error(f"Error releasing video source: {e}")
        
        # Destroy all OpenCV windows
        try:
            cv2.destroyAllWindows()
            logger.info("Display windows closed")
            print("Display windows closed")
        except Exception as e:
            logger.error(f"Error closing display windows: {e}")
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit - ensures resources are released."""
        self.stop()
        return False
