import os
from ultralytics import YOLO

# Load model once on import
MODEL_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "models", "yolov8n.pt")

try:
    if os.path.exists(MODEL_PATH):
        yolo_model = YOLO(MODEL_PATH)
    else:
        # Fallback or download if missing (although should exist per setup)
        yolo_model = YOLO("yolov8n.pt")
except Exception as e:
    print(f"Error loading YOLOv8 model: {e}")
    yolo_model = None

# COCO Classes of interest:
# 0: person, 63: laptop, 67: cell phone, 73: book, and we can also check for 62: keyboard/mouse/etc.
INTEREST_CLASSES = {
    0: "person",
    63: "laptop",
    67: "cell phone",
    73: "book"
}

def detect_objects(frame):
    """Performs YOLOv8 object detection on the frame.
    Returns a list of dictionaries, e.g., [{'class_name': 'cell phone', 'box': (x1, y1, x2, y2), 'confidence': 0.85}]
    """
    if yolo_model is None:
        return []

    try:
        results = yolo_model(frame, verbose=False)
        detections = []
        
        for result in results:
            boxes = result.boxes
            for box in boxes:
                cls_id = int(box.cls[0].item())
                if cls_id in INTEREST_CLASSES:
                    x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
                    conf = float(box.conf[0].item())
                    
                    class_name = INTEREST_CLASSES[cls_id]
                    # Also map potential tablet detection (often detected as cell phone or laptop)
                    # We can report it as the detected class or let the UI handle it.
                    
                    detections.append({
                        "class_name": class_name,
                        "box": (x1, y1, x2, y2),
                        "confidence": round(conf, 2)
                    })
        return detections
    except Exception as e:
        print(f"Error in YOLO inference: {e}")
        return []
