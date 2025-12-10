"""Object detection using pre-trained models (YOLO, Faster R-CNN)."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Tuple
import numpy as np
from ultralytics import YOLO


@dataclass
class Detection:
    """Represents a single object detection.
    
    Attributes:
        bbox: Bounding box coordinates (x1, y1, x2, y2) in pixels
        class_id: Integer class ID
        class_name: Human-readable class name
        confidence: Detection confidence score (0.0 to 1.0)
    """
    bbox: Tuple[int, int, int, int]
    class_id: int
    class_name: str
    confidence: float


class ObjectDetector(ABC):
    """Abstract base class for object detectors."""
    
    @abstractmethod
    def detect(self, frame: np.ndarray) -> List[Detection]:
        """Detect objects in a frame.
        
        Args:
            frame: Input frame as numpy array (height, width, 3)
            
        Returns:
            List of Detection objects
        """
        pass
    
    @abstractmethod
    def get_class_names(self) -> List[str]:
        """Get list of class names the detector can identify.
        
        Returns:
            List of class name strings
        """
        pass


class YOLODetector(ObjectDetector):
    """Object detector using YOLO (You Only Look Once) model."""
    
    def __init__(self, model_path: str = "yolov8n.pt", confidence_threshold: float = 0.5):
        """Initialize YOLO detector.
        
        Args:
            model_path: Path to YOLO model weights (default: YOLOv8 nano)
            confidence_threshold: Minimum confidence score for detections (0.0 to 1.0)
        """
        self.confidence_threshold = confidence_threshold
        self.model_path = model_path
        
        try:
            # Load YOLO model (will download if not present)
            self.model = YOLO(model_path)
            self._class_names = self.model.names  # Dict mapping class_id to name
        except Exception as e:
            raise RuntimeError(f"Failed to load YOLO model from '{model_path}': {e}")
    
    def detect(self, frame: np.ndarray) -> List[Detection]:
        """Detect objects in a frame using YOLO.
        
        Args:
            frame: Input frame as numpy array (height, width, 3)
            
        Returns:
            List of Detection objects
        """
        if frame is None or frame.size == 0:
            return []
        
        try:
            # Run inference
            results = self.model(frame, verbose=False)
            
            detections = []
            
            # Process results
            for result in results:
                boxes = result.boxes
                
                if boxes is None or len(boxes) == 0:
                    continue
                
                for box in boxes:
                    # Get confidence score
                    confidence = float(box.conf[0])
                    
                    # Filter by confidence threshold
                    if confidence < self.confidence_threshold:
                        continue
                    
                    # Get bounding box coordinates (x1, y1, x2, y2)
                    xyxy = box.xyxy[0].cpu().numpy()
                    x1, y1, x2, y2 = map(int, xyxy)
                    
                    # Get class ID and name
                    class_id = int(box.cls[0])
                    class_name = self._class_names.get(class_id, f"class_{class_id}")
                    
                    detection = Detection(
                        bbox=(x1, y1, x2, y2),
                        class_id=class_id,
                        class_name=class_name,
                        confidence=confidence
                    )
                    detections.append(detection)
            
            return detections
            
        except Exception as e:
            # Log error but don't crash - return empty list
            print(f"Error during YOLO detection: {e}")
            return []
    
    def get_class_names(self) -> List[str]:
        """Get list of class names YOLO can detect.
        
        Returns:
            List of class name strings
        """
        # Convert dict to list, sorted by class ID
        max_id = max(self._class_names.keys()) if self._class_names else 0
        class_list = []
        for i in range(max_id + 1):
            class_list.append(self._class_names.get(i, f"class_{i}"))
        return class_list


class FasterRCNNDetector(ObjectDetector):
    """Object detector using Faster R-CNN model from torchvision."""
    
    # COCO class names (91 classes, index 0 is background)
    COCO_CLASSES = [
        '__background__', 'person', 'bicycle', 'car', 'motorcycle', 'airplane', 'bus',
        'train', 'truck', 'boat', 'traffic light', 'fire hydrant', 'N/A', 'stop sign',
        'parking meter', 'bench', 'bird', 'cat', 'dog', 'horse', 'sheep', 'cow',
        'elephant', 'bear', 'zebra', 'giraffe', 'N/A', 'backpack', 'umbrella', 'N/A', 'N/A',
        'handbag', 'tie', 'suitcase', 'frisbee', 'skis', 'snowboard', 'sports ball',
        'kite', 'baseball bat', 'baseball glove', 'skateboard', 'surfboard', 'tennis racket',
        'bottle', 'N/A', 'wine glass', 'cup', 'fork', 'knife', 'spoon', 'bowl',
        'banana', 'apple', 'sandwich', 'orange', 'broccoli', 'carrot', 'hot dog', 'pizza',
        'donut', 'cake', 'chair', 'couch', 'potted plant', 'bed', 'N/A', 'dining table',
        'N/A', 'N/A', 'toilet', 'N/A', 'tv', 'laptop', 'mouse', 'remote', 'keyboard',
        'cell phone', 'microwave', 'oven', 'toaster', 'sink', 'refrigerator', 'N/A', 'book',
        'clock', 'vase', 'scissors', 'teddy bear', 'hair drier', 'toothbrush'
    ]
    
    def __init__(self, confidence_threshold: float = 0.5, use_gpu: bool = True):
        """Initialize Faster R-CNN detector.
        
        Args:
            confidence_threshold: Minimum confidence score for detections (0.0 to 1.0)
            use_gpu: Whether to use GPU if available
        """
        self.confidence_threshold = confidence_threshold
        
        try:
            import torch
            import torchvision
            from torchvision.models.detection import fasterrcnn_resnet50_fpn
            from torchvision.models.detection import FasterRCNN_ResNet50_FPN_Weights
            
            # Determine device
            if use_gpu and torch.cuda.is_available():
                self.device = torch.device('cuda')
            else:
                self.device = torch.device('cpu')
            
            # Load pre-trained Faster R-CNN model
            weights = FasterRCNN_ResNet50_FPN_Weights.DEFAULT
            self.model = fasterrcnn_resnet50_fpn(weights=weights)
            self.model.to(self.device)
            self.model.eval()
            
            # Store transforms
            self.transforms = weights.transforms()
            
        except ImportError as e:
            raise RuntimeError(f"Failed to import required libraries (torch/torchvision): {e}")
        except Exception as e:
            raise RuntimeError(f"Failed to load Faster R-CNN model: {e}")
    
    def detect(self, frame: np.ndarray) -> List[Detection]:
        """Detect objects in a frame using Faster R-CNN.
        
        Args:
            frame: Input frame as numpy array (height, width, 3)
            
        Returns:
            List of Detection objects
        """
        if frame is None or frame.size == 0:
            return []
        
        try:
            import torch
            
            # Convert BGR to RGB (OpenCV uses BGR)
            frame_rgb = frame[:, :, ::-1].copy()
            
            # Convert to tensor and normalize
            frame_tensor = torch.from_numpy(frame_rgb).permute(2, 0, 1).float() / 255.0
            frame_tensor = frame_tensor.to(self.device)
            
            # Run inference
            with torch.no_grad():
                predictions = self.model([frame_tensor])
            
            detections = []
            
            # Process predictions
            pred = predictions[0]
            boxes = pred['boxes'].cpu().numpy()
            labels = pred['labels'].cpu().numpy()
            scores = pred['scores'].cpu().numpy()
            
            for box, label, score in zip(boxes, labels, scores):
                # Filter by confidence threshold
                if score < self.confidence_threshold:
                    continue
                
                # Get bounding box coordinates
                x1, y1, x2, y2 = map(int, box)
                
                # Get class name
                class_id = int(label)
                class_name = self.COCO_CLASSES[class_id] if class_id < len(self.COCO_CLASSES) else f"class_{class_id}"
                
                detection = Detection(
                    bbox=(x1, y1, x2, y2),
                    class_id=class_id,
                    class_name=class_name,
                    confidence=float(score)
                )
                detections.append(detection)
            
            return detections
            
        except Exception as e:
            # Log error but don't crash - return empty list
            print(f"Error during Faster R-CNN detection: {e}")
            return []
    
    def get_class_names(self) -> List[str]:
        """Get list of class names Faster R-CNN can detect.
        
        Returns:
            List of class name strings (COCO classes)
        """
        return self.COCO_CLASSES.copy()
