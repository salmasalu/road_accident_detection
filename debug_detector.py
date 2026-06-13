import cv2
from detector import detect_objects, draw_detections

cap = cv2.VideoCapture(0)

print("Opening camera...")

frame_count = 0

while True:
    ret, frame = cap.read()
    if not ret:
        print("Failed to read frame")
        break

    frame_count += 1

    detections = detect_objects(frame, conf_threshold=0.4)
    frame = draw_detections(frame, detections)

    if frame_count % 30 == 0:
        print(f"Detected {len(detections)} objects")

    cv2.imshow("Detector Debug", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()