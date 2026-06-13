import cv2
import time
import csv
import os
from datetime import datetime

import config
from detector import detect_objects
from tracker import ObjectTracker
from incident_analyzer import IncidentAnalyzer
from severity_engine import SeverityEngine
from alert import AlertManager
from db import insert_event, init_db

# Initialize DB
init_db()

# Initialize components
tracker = ObjectTracker()
analyzer = IncidentAnalyzer(
    collision_iou_threshold=config.COLLISION_IOU_THRESHOLD,
    stop_speed_threshold=config.SUDDEN_STOP_SPEED_THRESHOLD,
    stationary_frames_threshold=config.STATIONARY_FRAMES_THRESHOLD
)
severity_engine = SeverityEngine()
alert_manager = AlertManager(
    email_sender=config.EMAIL_SENDER,
    email_password=config.EMAIL_PASSWORD,
    email_receivers=config.EMAIL_RECEIVERS,
    alert_threshold=config.SEVERITY_ALERT_THRESHOLD,
    cooldown_seconds=config.ALERT_COOLDOWN_SECONDS
)

CAMERA_ID = "CAM_01"
LOCATION = "NH-66, Kerala"
FRAME_SKIP = config.FRAME_SKIP

# CSV log setup
os.makedirs("logs", exist_ok=True)
csv_exists = os.path.exists(config.LOG_FILE)
csv_file = open(config.LOG_FILE, "a", newline="")
csv_writer = csv.DictWriter(csv_file, fieldnames=[
    "time", "camera", "location", "level", "score", "summary"
])
if not csv_exists:
    csv_writer.writeheader()

print("🚦 Road Accident Detection System started")
print(f"   Camera  : {config.CAMERA_SOURCE}")
print(f"   Location: {LOCATION}")
print("   Press Q to quit\n")

cap = cv2.VideoCapture(config.CAMERA_SOURCE)

if not cap.isOpened():
    print("❌ Cannot open camera")
    exit()

frame_count = 0

try:
    while True:
        ret, frame = cap.read()
        if not ret:
            print("❌ Frame read failed")
            break

        frame_count += 1

        # Skip frames for performance
        if frame_count % FRAME_SKIP != 0:
            cv2.imshow("Road Accident Detection", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
            continue

        # Resize for consistency
        frame = cv2.resize(frame, (640, 480))

        # Detect
        detections = detect_objects(frame, conf_threshold=config.CONFIDENCE_THRESHOLD)

        # Track
        detections = tracker.update(detections)

        # Analyze incidents
        incidents = analyzer.analyze(detections, tracker)

        # Score severity
        result = severity_engine.calculate(incidents)

        level = result["level"]
        score = result["score"]
        summary = result.get("summary", "No incident")
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        print(f"[{now}] {level} | Score: {score} | {summary}")

        # Save to DB
        insert_event({
            "time": now,
            "camera": CAMERA_ID,
            "location": LOCATION,
            "level": level,
            "score": score,
            "summary": summary
        })

        # Save to CSV
        csv_writer.writerow({
            "time": now,
            "camera": CAMERA_ID,
            "location": LOCATION,
            "level": level,
            "score": score,
            "summary": summary
        })
        csv_file.flush()

        # Screenshot on serious/critical
        screenshot_path = None
        if score >= config.SEVERITY_ALERT_THRESHOLD:
            screenshot_path = os.path.join(
                config.SCREENSHOT_DIR,
                f"{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
            )
            cv2.imwrite(screenshot_path, frame)

        # Send alert
        alert_manager.send_alert(
            {
                "score": score,
                "level": level,
                "reason_str": summary,
                "camera_id": CAMERA_ID,
                "location": LOCATION
            },
            screenshot_path=screenshot_path
        )

        # Draw detections on frame
        for det in detections:
            x1, y1, x2, y2 = det["bbox"]
            label = f"{det['class']} {det.get('id', '')} {det['confidence']:.2f}"
            color = (0, 255, 0) if det["class"] != "person" else (255, 165, 0)
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            cv2.putText(frame, label, (x1, y1 - 8),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)

        # Overlay severity on frame
        overlay_color = (0, 255, 0)
        if level == "MINOR":
            overlay_color = (0, 165, 255)
        elif level == "SERIOUS":
            overlay_color = (0, 0, 255)
        elif level == "CRITICAL":
            overlay_color = (0, 0, 200)

        cv2.putText(frame, f"{level} | Score: {score}", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.0, overlay_color, 2)

        cv2.imshow("Road Accident Detection", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

except KeyboardInterrupt:
    print("\n⛔ Stopped by user")

finally:
    cap.release()
    cv2.destroyAllWindows()
    csv_file.close()
    print("✅ System shut down cleanly")