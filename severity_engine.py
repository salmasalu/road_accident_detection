class SeverityEngine:
    def __init__(self):
        self.incident_history = []

    def calculate(self, incidents):
        total_score = 0
        reasons = set()

        for inc in incidents:
            base = inc.get("severity_hint", 50)
            confidence = inc.get("confidence", 1.0)

            # Weighted scoring
            weighted_score = base * confidence
            total_score += weighted_score

            reasons.add(inc["type"])

        # Normalize
        total_score = min(int(total_score), 100)

        # Level classification
        if total_score >= 80:
            level = "CRITICAL"
        elif total_score >= 50:
            level = "SERIOUS"
        elif total_score > 0:
            level = "MINOR"
        else:
            level = "NORMAL"

        return {
            "score": total_score,
            "level": level,
            "incident_types": list(reasons),
            "summary": self._build_summary(reasons)
        }

    def _build_summary(self, reasons):
        mapping = {
            "collision": "Vehicle collision detected",
            "near_miss": "Near-miss detected",
            "person_on_road": "Person on road",
            "sudden_stop": "Vehicle sudden stop"
        }

        return " + ".join([mapping.get(r, r) for r in reasons]) if reasons else "No incident"