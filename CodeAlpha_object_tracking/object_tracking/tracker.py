"""Object tracking using SORT and Deep SORT algorithms."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List
import numpy as np
from filterpy.kalman import KalmanFilter
from scipy.optimize import linear_sum_assignment

from object_tracking.detector import Detection


@dataclass
class TrackedObject:
    """Represents a tracked object with its detection and tracking ID.
    
    Attributes:
        track_id: Unique tracking ID
        detection: Detection object with bbox, class, and confidence
        age: Number of frames this object has been tracked
    """
    track_id: int
    detection: Detection
    age: int = 0


class ObjectTracker(ABC):
    """Abstract base class for object trackers."""
    
    @abstractmethod
    def update(self, detections: List[Detection]) -> List[TrackedObject]:
        """Update tracker with new detections.
        
        Args:
            detections: List of Detection objects from current frame
            
        Returns:
            List of TrackedObject with tracking IDs
        """
        pass


class SORTTracker(ObjectTracker):
    """Simple Online and Realtime Tracking (SORT) algorithm.
    
    SORT uses Kalman filtering for motion prediction and Hungarian algorithm
    for data association between detections and tracks.
    """
    
    def __init__(self, max_age: int = 30, min_hits: int = 3, iou_threshold: float = 0.3):
        """Initialize SORT tracker.
        
        Args:
            max_age: Maximum number of frames to keep alive a track without detections
            min_hits: Minimum number of detections before a track is confirmed
            iou_threshold: Minimum IOU for matching detections to tracks
        """
        self.max_age = max_age
        self.min_hits = min_hits
        self.iou_threshold = iou_threshold
        
        self.tracks: List['Track'] = []
        self.next_id = 1
    
    def update(self, detections: List[Detection]) -> List[TrackedObject]:
        """Update tracker with new detections.
        
        Args:
            detections: List of Detection objects from current frame
            
        Returns:
            List of TrackedObject with tracking IDs
        """
        # Predict new locations of existing tracks
        for track in self.tracks:
            track.predict()
        
        # Convert detections to bbox format for matching
        det_bboxes = np.array([self._detection_to_bbox(d) for d in detections]) if detections else np.empty((0, 4))
        
        # Get predicted bboxes from tracks
        track_bboxes = np.array([track.get_state() for track in self.tracks]) if self.tracks else np.empty((0, 4))
        
        # Match detections to tracks using Hungarian algorithm
        matched, unmatched_dets, unmatched_trks = self._associate_detections_to_tracks(
            det_bboxes, track_bboxes, self.iou_threshold
        )
        
        # Update matched tracks with assigned detections
        for det_idx, trk_idx in matched:
            self.tracks[trk_idx].update(det_bboxes[det_idx], detections[det_idx])
        
        # Create new tracks for unmatched detections
        for det_idx in unmatched_dets:
            track = Track(self.next_id, det_bboxes[det_idx], detections[det_idx])
            self.tracks.append(track)
            self.next_id += 1
        
        # Remove dead tracks
        self.tracks = [t for t in self.tracks if t.time_since_update <= self.max_age]
        
        # Return confirmed tracks
        tracked_objects = []
        for track in self.tracks:
            if track.hits >= self.min_hits or track.age <= self.min_hits:
                tracked_objects.append(TrackedObject(
                    track_id=track.id,
                    detection=track.last_detection,
                    age=track.age
                ))
        
        return tracked_objects
    
    def _detection_to_bbox(self, detection: Detection) -> np.ndarray:
        """Convert Detection to bbox array [x1, y1, x2, y2]."""
        return np.array(detection.bbox, dtype=float)
    
    def _associate_detections_to_tracks(self, detections: np.ndarray, tracks: np.ndarray, 
                                       iou_threshold: float = 0.3):
        """Associate detections to tracks using IOU and Hungarian algorithm.
        
        Returns:
            matched: List of (detection_idx, track_idx) pairs
            unmatched_detections: List of detection indices
            unmatched_tracks: List of track indices
        """
        if len(tracks) == 0:
            return [], list(range(len(detections))), []
        
        if len(detections) == 0:
            return [], [], list(range(len(tracks)))
        
        # Compute IOU matrix
        iou_matrix = np.zeros((len(detections), len(tracks)))
        for d in range(len(detections)):
            for t in range(len(tracks)):
                iou_matrix[d, t] = self._iou(detections[d], tracks[t])
        
        # Use Hungarian algorithm for optimal assignment
        # Convert IOU to cost (1 - IOU)
        cost_matrix = 1 - iou_matrix
        row_ind, col_ind = linear_sum_assignment(cost_matrix)
        
        # Filter matches by IOU threshold
        matched = []
        unmatched_detections = list(range(len(detections)))
        unmatched_tracks = list(range(len(tracks)))
        
        for d, t in zip(row_ind, col_ind):
            if iou_matrix[d, t] >= iou_threshold:
                matched.append((d, t))
                unmatched_detections.remove(d)
                unmatched_tracks.remove(t)
        
        return matched, unmatched_detections, unmatched_tracks
    
    def _iou(self, bbox1: np.ndarray, bbox2: np.ndarray) -> float:
        """Calculate Intersection over Union (IOU) between two bboxes.
        
        Args:
            bbox1: [x1, y1, x2, y2]
            bbox2: [x1, y1, x2, y2]
            
        Returns:
            IOU value between 0 and 1
        """
        # Get intersection coordinates
        x1 = max(bbox1[0], bbox2[0])
        y1 = max(bbox1[1], bbox2[1])
        x2 = min(bbox1[2], bbox2[2])
        y2 = min(bbox1[3], bbox2[3])
        
        # Calculate intersection area
        intersection = max(0, x2 - x1) * max(0, y2 - y1)
        
        # Calculate union area
        bbox1_area = (bbox1[2] - bbox1[0]) * (bbox1[3] - bbox1[1])
        bbox2_area = (bbox2[2] - bbox2[0]) * (bbox2[3] - bbox2[1])
        union = bbox1_area + bbox2_area - intersection
        
        # Avoid division by zero
        if union == 0:
            return 0.0
        
        return intersection / union


class Track:
    """Represents a single tracked object using Kalman filter."""
    
    def __init__(self, track_id: int, bbox: np.ndarray, detection: Detection):
        """Initialize track with first detection.
        
        Args:
            track_id: Unique tracking ID
            bbox: Initial bounding box [x1, y1, x2, y2]
            detection: Initial Detection object
        """
        self.id = track_id
        self.kf = self._init_kalman_filter(bbox)
        self.time_since_update = 0
        self.hits = 1
        self.age = 0
        self.last_detection = detection
    
    def _init_kalman_filter(self, bbox: np.ndarray) -> KalmanFilter:
        """Initialize Kalman filter for bbox tracking.
        
        State: [x, y, w, h, vx, vy, vw, vh]
        Measurement: [x, y, w, h]
        """
        kf = KalmanFilter(dim_x=8, dim_z=4)
        
        # State transition matrix (constant velocity model)
        kf.F = np.array([
            [1, 0, 0, 0, 1, 0, 0, 0],
            [0, 1, 0, 0, 0, 1, 0, 0],
            [0, 0, 1, 0, 0, 0, 1, 0],
            [0, 0, 0, 1, 0, 0, 0, 1],
            [0, 0, 0, 0, 1, 0, 0, 0],
            [0, 0, 0, 0, 0, 1, 0, 0],
            [0, 0, 0, 0, 0, 0, 1, 0],
            [0, 0, 0, 0, 0, 0, 0, 1]
        ])
        
        # Measurement matrix
        kf.H = np.array([
            [1, 0, 0, 0, 0, 0, 0, 0],
            [0, 1, 0, 0, 0, 0, 0, 0],
            [0, 0, 1, 0, 0, 0, 0, 0],
            [0, 0, 0, 1, 0, 0, 0, 0]
        ])
        
        # Measurement noise
        kf.R *= 10.0
        
        # Process noise
        kf.Q[-1, -1] *= 0.01
        kf.Q[4:, 4:] *= 0.01
        
        # Initial state
        x, y, w, h = self._bbox_to_xywh(bbox)
        kf.x[:4] = [[x], [y], [w], [h]]
        
        return kf
    
    def predict(self):
        """Predict next state using Kalman filter."""
        self.kf.predict()
        self.age += 1
        self.time_since_update += 1
    
    def update(self, bbox: np.ndarray, detection: Detection):
        """Update track with new detection."""
        x, y, w, h = self._bbox_to_xywh(bbox)
        self.kf.update([[x], [y], [w], [h]])
        self.time_since_update = 0
        self.hits += 1
        self.last_detection = detection
    
    def get_state(self) -> np.ndarray:
        """Get current bbox state [x1, y1, x2, y2]."""
        x, y, w, h = self.kf.x[:4].flatten()
        return self._xywh_to_bbox(x, y, w, h)
    
    def _bbox_to_xywh(self, bbox: np.ndarray) -> tuple:
        """Convert [x1, y1, x2, y2] to [x_center, y_center, width, height]."""
        x1, y1, x2, y2 = bbox
        w = x2 - x1
        h = y2 - y1
        x = x1 + w / 2
        y = y1 + h / 2
        return x, y, w, h
    
    def _xywh_to_bbox(self, x: float, y: float, w: float, h: float) -> np.ndarray:
        """Convert [x_center, y_center, width, height] to [x1, y1, x2, y2]."""
        x1 = x - w / 2
        y1 = y - h / 2
        x2 = x + w / 2
        y2 = y + h / 2
        return np.array([x1, y1, x2, y2])



class DeepSORTTracker(ObjectTracker):
    """Deep SORT tracker with appearance feature extraction for re-identification.
    
    Deep SORT extends SORT by adding appearance features to improve tracking
    through occlusions and reduce identity switches.
    """
    
    def __init__(self, max_age: int = 30, n_init: int = 3, max_iou_distance: float = 0.7):
        """Initialize Deep SORT tracker.
        
        Args:
            max_age: Maximum number of frames to keep alive a track without detections
            n_init: Number of consecutive detections before a track is confirmed
            max_iou_distance: Maximum IOU distance for matching (1 - IOU threshold)
        """
        self.max_age = max_age
        self.n_init = n_init
        self.max_iou_distance = max_iou_distance
        
        try:
            from deep_sort_realtime.deepsort_tracker import DeepSort
            
            # Initialize Deep SORT with configuration
            self.tracker = DeepSort(
                max_age=max_age,
                n_init=n_init,
                max_iou_distance=max_iou_distance,
                embedder="mobilenet",  # Use MobileNet for feature extraction
                embedder_gpu=False  # Can be set to True if GPU available
            )
        except ImportError as e:
            raise RuntimeError(f"Failed to import deep-sort-realtime: {e}. Install with: pip install deep-sort-realtime")
        except Exception as e:
            raise RuntimeError(f"Failed to initialize Deep SORT tracker: {e}")
    
    def update(self, detections: List[Detection]) -> List[TrackedObject]:
        """Update tracker with new detections.
        
        Args:
            detections: List of Detection objects from current frame
            
        Returns:
            List of TrackedObject with tracking IDs
        """
        # Convert detections to Deep SORT format
        # Deep SORT expects: [[x1, y1, w, h, confidence], ...]
        raw_detections = []
        for det in detections:
            x1, y1, x2, y2 = det.bbox
            w = x2 - x1
            h = y2 - y1
            raw_detections.append(([x1, y1, w, h], det.confidence, det.class_name))
        
        # Update tracker
        try:
            tracks = self.tracker.update_tracks(raw_detections, frame=None)
        except Exception as e:
            print(f"Error updating Deep SORT tracker: {e}")
            return []
        
        # Convert tracks to TrackedObject format
        tracked_objects = []
        for track in tracks:
            if not track.is_confirmed():
                continue
            
            # Get track bounding box
            ltrb = track.to_ltrb()  # Returns [left, top, right, bottom]
            x1, y1, x2, y2 = map(int, ltrb)
            
            # Find corresponding detection (use the most recent one)
            # For simplicity, we'll create a detection from track state
            detection = Detection(
                bbox=(x1, y1, x2, y2),
                class_id=0,  # Deep SORT doesn't maintain class_id directly
                class_name=track.get_det_class() if hasattr(track, 'get_det_class') else "object",
                confidence=track.get_det_conf() if hasattr(track, 'get_det_conf') else 1.0
            )
            
            tracked_obj = TrackedObject(
                track_id=track.track_id,
                detection=detection,
                age=track.age if hasattr(track, 'age') else 0
            )
            tracked_objects.append(tracked_obj)
        
        return tracked_objects
