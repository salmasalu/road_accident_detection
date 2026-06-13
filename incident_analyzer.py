import numpy as np


def calculate_iou(box1, box2):
    x1 = max(box1[0], box2[0])
    y1 = max(box1[1], box2[1])
    x2 = min(box1[2], box2[2])
    y2 = min(box1[3], box2[3])
    intersection = max(0, x2 - x1) * max(0, y2 - y1)
    area1 = (box1[2] - box1[0]) * (box1[3] - box1[1])
    area2 = (box2[2] - box2[0]) * (box2[3] - box2[1])
    union = area1 + area2 - intersection
    return intersection / union if union > 0 else 0.0


def calculate_distance(box1, box2):
    cx1 = (box1[0] + box1[2]) / 2
    cy1 = (box1[1] + box1[3]) / 2
    cx2 = (box2[0] + box2[2]) / 2
    cy2 = (box2[1] + box2[3]) / 2
    return np.sqrt((cx1 - cx2) ** 2 + (cy1 - cy2) ** 2)


def is_approaching(tracker, id1, id2):
    """Check if two tracked objects are moving toward each other"""
    history1 = tracker.tracks.get(id1, {}).get("history", [])
    history2 = tracker.tracks.get(id2, {}).get("history", [])

    if len(history1) < 3 or len(history2) < 3:
        return False

    prev_dist = np.sqrt(
        (history1[-3][0] - history2[-3][0]) ** 2 +
        (history1[-3][1] - history2[-3][1]) ** 2
    )
    curr_dist = np.sqrt(
        (history1[-1][0] - history2[-1][0]) ** 2 +
        (history1[-1][1] - history2[-1][1]) ** 2
    )

    return curr_dist < prev_dist


class IncidentAnalyzer:
    def __init__(
        self,
        collision_iou_threshold=0.3,
        stop_speed_threshold=2.0,
        stationary_frames_threshold=10,
        near_miss_distance=120,
        near_miss_speed=15.0
    ):
        self.collision_iou_threshold = collision_iou_threshold
        self.stop_speed_threshold = stop_speed_threshold
        self.stationary_frames_threshold = stationary_frames_threshold
        self.near_miss_distance = near_miss_distance
        self.near_miss_speed = near_miss_speed

        self.stationary_counts_person = {}
        self.stationary_counts_vehicle = {}

    def analyze(self, detections, tracker):
        incidents = []

        vehicles = [d for d in detections if d["class"] != "person"]
        persons = [d for d in detections if d["class"] == "person"]

        # 1 — Collision detection (IoU overlap)
        for i in range(len(vehicles)):
            for j in range(i + 1, len(vehicles)):
                iou = calculate_iou(vehicles[i]["bbox"], vehicles[j]["bbox"])

                if iou > self.collision_iou_threshold:
                    incidents.append({
                        "type": "collision",
                        "confidence": round(iou, 2),
                        "severity_hint": 90,
                        "description": f"Vehicle overlap IoU={iou:.2f}"
                    })

        # 2 — Near-miss detection (close + fast + approaching)
        for i in range(len(vehicles)):
            for j in range(i + 1, len(vehicles)):
                v1 = vehicles[i]
                v2 = vehicles[j]

                if "id" not in v1 or "id" not in v2:
                    continue

                dist = calculate_distance(v1["bbox"], v2["bbox"])
                speed1 = tracker.get_speed(v1["id"])
                speed2 = tracker.get_speed(v2["id"])
                approaching = is_approaching(tracker, v1["id"], v2["id"])

                if (
                    dist < self.near_miss_distance and
                    (speed1 > self.near_miss_speed or speed2 > self.near_miss_speed) and
                    approaching
                ):
                    incidents.append({
                        "type": "near_miss",
                        "confidence": round(1 - (dist / self.near_miss_distance), 2),
                        "severity_hint": 65,
                        "description": f"Near-miss dist={dist:.1f}px speed1={speed1:.1f} speed2={speed2:.1f}"
                    })

        # 3 — Person stationary on road
        for person in persons:
            if "id" not in person:
                continue

            pid = person["id"]
            speed = tracker.get_speed(pid)

            if speed < self.stop_speed_threshold:
                self.stationary_counts_person[pid] = self.stationary_counts_person.get(pid, 0) + 1
            else:
                self.stationary_counts_person[pid] = 0

            if self.stationary_counts_person[pid] > self.stationary_frames_threshold:
                incidents.append({
                    "type": "person_on_road",
                    "confidence": 0.8,
                    "severity_hint": 75,
                    "description": f"Person stationary {self.stationary_counts_person[pid]} frames"
                })

        # 4 — Sudden stop (vehicle)
        for vehicle in vehicles:
            if "id" not in vehicle:
                continue

            vid = vehicle["id"]
            speed = tracker.get_speed(vid)

            if speed < self.stop_speed_threshold:
                self.stationary_counts_vehicle[vid] = self.stationary_counts_vehicle.get(vid, 0) + 1
            else:
                self.stationary_counts_vehicle[vid] = 0

            if self.stationary_counts_vehicle[vid] > self.stationary_frames_threshold:
                incidents.append({
                    "type": "sudden_stop",
                    "confidence": 0.85,
                    "severity_hint": 70,
                    "description": f"Vehicle stationary {self.stationary_counts_vehicle[vid]} frames"
                })

        return incidents