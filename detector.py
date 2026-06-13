import cv2
from ultralytics import YOLO

# Load once (good for performance)
model = YOLO("yolov8n.pt")

ALLOWED_CLASSES = ["car", "truck", "bus", "motorcycle", "bicycle", "person"]


def detect_objects(frame, conf_threshold=0.4):
    """
    Input:
        frame (numpy array)
    Output:
        list of detections
    """
    results = model(frame, conf=conf_threshold, verbose=False)
    detections = []

    for result in results:
        for box in result.boxes:
            class_id = int(box.cls[0])
            class_name = model.names[class_id]

            if class_name not in ALLOWED_CLASSES:
                continue

            x1, y1, x2, y2 = map(int, box.xyxy[0])
            confidence = float(box.conf[0])

            detections.append({
                "class": class_name,
                "confidence": confidence,
                "bbox": (x1, y1, x2, y2)
            })

    return detections


def draw_detections(frame, detections):
    for det in detections:
        x1, y1, x2, y2 = det["bbox"]
        label = f"{det['class']} {det['confidence']:.2f}"

        color = (0, 255, 0) if det["class"] != "person" else (255, 165, 0)
        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
        cv2.putText(frame, label, (x1, y1 - 8),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)

    return frame