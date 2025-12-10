# Real-Time Object Detection and Tracking System

A Python application for real-time object detection and tracking using state-of-the-art deep learning models (YOLO, Faster R-CNN) and tracking algorithms (SORT, Deep SORT).

## Features

- **Multiple Detection Models**
  - YOLO (YOLOv8): Fast, lightweight, ideal for real-time applications
  - Faster R-CNN: Higher accuracy for demanding scenarios

- **Advanced Tracking Algorithms**
  - SORT: Simple Online and Realtime Tracking with Kalman filtering
  - Deep SORT: Enhanced tracking with appearance-based re-identification

- **Real-Time Performance**
  - Live FPS display
  - Optimized processing pipeline
  - GPU acceleration support

- **Flexible Configuration**
  - YAML configuration files
  - Command-line argument overrides
  - Multiple video source support (webcam, video files)

- **Comprehensive Visualization**
  - Bounding boxes with class labels
  - Unique tracking IDs
  - Color-coded object classes
  - Real-time FPS counter

## Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Optional: GPU Support

For GPU acceleration with Faster R-CNN:

```bash
# Install PyTorch with CUDA support
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
```

## Quick Start

### Using Webcam

```bash
python -m object_tracking.main
```

### Using Video File

```bash
python -m object_tracking.main --source video.mp4
```

### With Configuration File

```bash
python -m object_tracking.main --config config.yaml
```

## Usage

### Command-Line Arguments

```
python -m object_tracking.main [OPTIONS]

Options:
  -h, --help            Show help message and exit
  -c, --config PATH     Path to configuration file (YAML)
  -s, --source SOURCE   Video source: webcam ID (0) or video file path
  -m, --model MODEL     Detection model: yolo or faster_rcnn
  -t, --tracker TRACKER Tracking algorithm: sort or deep_sort
  --confidence FLOAT    Confidence threshold (0.0 to 1.0)
  --model-path PATH     Path to custom model weights
  --window-name NAME    Display window name
```

### Examples

#### Example 1: Webcam with YOLO and SORT

```bash
python -m object_tracking.main --source 0 --model yolo --tracker sort
```

#### Example 2: Video File with Faster R-CNN and Deep SORT

```bash
python -m object_tracking.main --source video.mp4 --model faster_rcnn --tracker deep_sort
```

#### Example 3: Custom Confidence Threshold

```bash
python -m object_tracking.main --source 0 --confidence 0.7
```

#### Example 4: Using Configuration File with Overrides

```bash
python -m object_tracking.main --config config.yaml --confidence 0.6
```

## Configuration

### Configuration File (config.yaml)

```yaml
# Video source: webcam ID or file path
video_source: 0

# Detection model: yolo or faster_rcnn
model_type: "yolo"

# Tracking algorithm: sort or deep_sort
tracker_type: "sort"

# Confidence threshold (0.0 to 1.0)
confidence_threshold: 0.5

# Display window name
display_window_name: "Object Tracking"

# Optional: Custom model path
# model_path: "path/to/model.pt"
```

### Configuration Priority

Configuration values are applied in the following order (later overrides earlier):
1. Default values
2. Configuration file values
3. Command-line argument values

## Model Options

### YOLO (Recommended for Real-Time)

- **Speed**: Very fast (~30-60 FPS on CPU)
- **Accuracy**: Good
- **Use Case**: Real-time applications, resource-constrained environments
- **Model**: YOLOv8 nano (yolov8n.pt)

### Faster R-CNN

- **Speed**: Slower (~5-15 FPS on CPU, faster with GPU)
- **Accuracy**: Excellent
- **Use Case**: High-accuracy requirements, offline processing
- **Model**: ResNet50 FPN backbone

## Tracking Options

### SORT (Simple Online and Realtime Tracking)

- **Speed**: Very fast
- **Method**: Kalman filtering + Hungarian algorithm
- **Use Case**: Simple scenarios, real-time requirements
- **Pros**: Lightweight, fast
- **Cons**: May lose track during occlusions

### Deep SORT

- **Speed**: Moderate
- **Method**: SORT + appearance features (MobileNet)
- **Use Case**: Complex scenarios with occlusions
- **Pros**: Better re-identification, handles occlusions
- **Cons**: Slightly slower, requires more resources

## Keyboard Controls

- **'q'**: Quit the application

## Performance Tips

1. **For Maximum Speed**:
   - Use YOLO detector
   - Use SORT tracker
   - Lower confidence threshold (0.3-0.5)
   - Use webcam instead of high-resolution video files

2. **For Maximum Accuracy**:
   - Use Faster R-CNN detector
   - Use Deep SORT tracker
   - Higher confidence threshold (0.6-0.8)
   - Enable GPU acceleration

3. **Balanced Performance**:
   - Use YOLO detector
   - Use Deep SORT tracker
   - Confidence threshold 0.5
   - This provides good speed and tracking quality

## Troubleshooting

### Issue: "Failed to open video source"

**Solutions**:
- Check that webcam is connected and not in use by another application
- Verify video file path is correct and file exists
- Try different webcam ID (0, 1, 2, etc.)

### Issue: "Module not found" errors

**Solutions**:
- Ensure all dependencies are installed: `pip install -r requirements.txt`
- Check Python version is 3.8 or higher: `python --version`

### Issue: Low FPS / Slow performance

**Solutions**:
- Switch to YOLO detector instead of Faster R-CNN
- Switch to SORT tracker instead of Deep SORT
- Lower video resolution
- Enable GPU acceleration for Faster R-CNN
- Increase confidence threshold to reduce detections

### Issue: Objects not detected

**Solutions**:
- Lower confidence threshold (try 0.3-0.4)
- Ensure good lighting conditions
- Check that objects are within model's training classes (COCO dataset)
- Try different detection model

### Issue: Tracking IDs switch frequently

**Solutions**:
- Switch to Deep SORT tracker for better re-identification
- Adjust IOU threshold in tracker configuration
- Ensure consistent lighting and avoid rapid camera movements

## Development

### Running Tests

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_detector.py

# Run with coverage
pytest --cov=object_tracking
```

### Project Structure

```
object_tracking/
├── __init__.py
├── config.py          # Configuration management
├── video_source.py    # Video capture
├── detector.py        # Object detection (YOLO, Faster R-CNN)
├── tracker.py         # Object tracking (SORT, Deep SORT)
├── visualizer.py      # Visualization
├── app.py            # Main application controller
└── main.py           # CLI entry point

tests/
├── test_config.py
├── test_video_source.py
├── test_detector.py
├── test_tracker.py
├── test_visualizer.py
├── test_app.py
└── test_main.py
```

## Supported Object Classes

The system can detect 80 object classes from the COCO dataset, including:

- **People**: person
- **Vehicles**: bicycle, car, motorcycle, airplane, bus, train, truck, boat
- **Animals**: bird, cat, dog, horse, sheep, cow, elephant, bear, zebra, giraffe
- **Objects**: backpack, umbrella, handbag, tie, suitcase, frisbee, skis, snowboard, sports ball, kite, baseball bat, baseball glove, skateboard, surfboard, tennis racket, bottle, wine glass, cup, fork, knife, spoon, bowl, banana, apple, sandwich, orange, broccoli, carrot, hot dog, pizza, donut, cake, chair, couch, potted plant, bed, dining table, toilet, tv, laptop, mouse, remote, keyboard, cell phone, microwave, oven, toaster, sink, refrigerator, book, clock, vase, scissors, teddy bear, hair drier, toothbrush

## License

MIT License

## Acknowledgments

- **YOLO**: Ultralytics YOLOv8
- **Faster R-CNN**: torchvision implementation
- **SORT**: Alex Bewley et al.
- **Deep SORT**: Nicolai Wojke et al.
- **COCO Dataset**: Microsoft COCO

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## Support

For issues, questions, or suggestions, please open an issue on the project repository.
