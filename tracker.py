import numpy as np
import time

class ObjectTracker:
    def __init__(self, max_history=30, match_threshold=80):
        self.tracks = {}
        self.next_id = 0
        self.max_history = max_history
        self.match_threshold = match_threshold

    def update(self, detections):
        updated_tracks = {}

        for det in detections:
            x1, y1, x2, y2 = det["bbox"]
            cx = (x1 + x2) // 2
            cy = (y1 + y2) // 2
            center = (cx, cy)
            cls = det["class"]

            matched_id = self._match(center, cls)

            if matched_id is None:
                matched_id = self.next_id
                self.next_id += 1

            prev = self.tracks.get(matched_id, {})
            history = prev.get("history", [])
            timestamps = prev.get("timestamps", [])

            history.append(center)
            timestamps.append(time.time())

            if len(history) > self.max_history:
                history = history[-self.max_history:]
                timestamps = timestamps[-self.max_history:]

            updated_tracks[matched_id] = {
                "history": history,
                "timestamps": timestamps,
                "class": cls
            }

            det["id"] = matched_id
            det["center"] = center

        self.tracks = updated_tracks
        return detections

    def _match(self, center, cls):
        best_id = None
        best_dist = float("inf")

        for track_id, data in self.tracks.items():
            if data["class"] != cls:
                continue

            last = data["history"][-1]
            dist = np.sqrt((center[0] - last[0])**2 + (center[1] - last[1])**2)

            if dist < self.match_threshold and dist < best_dist:
                best_dist = dist
                best_id = track_id

        return best_id

    def get_speed(self, track_id):
        data = self.tracks.get(track_id, {})
        history = data.get("history", [])
        timestamps = data.get("timestamps", [])

        if len(history) < 2:
            return 0.0

        dx = history[-1][0] - history[-2][0]
        dy = history[-1][1] - history[-2][1]

        dt = timestamps[-1] - timestamps[-2]
        if dt == 0:
            return 0.0

        return float(np.sqrt(dx**2 + dy**2) / dt)