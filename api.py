from fastapi import FastAPI, Query
from db import get_events
from collections import Counter
import uvicorn

app = FastAPI(
    title="Road Accident Detection API",
    description="Real-time road accident detection and severity analysis system",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Road Accident Detection API is running",
        "endpoints": ["/alerts", "/alerts/latest", "/alerts/filter", "/stats"]
    }


@app.get("/alerts")
def get_all_alerts(limit: int = 20):
    """Get recent detection events"""
    return get_events(limit=limit)


@app.get("/alerts/latest")
def get_latest_alert():
    """Get the most recent detection event"""
    events = get_events(limit=1)
    return events[0] if events else {}


@app.get("/alerts/filter")
def filter_alerts(
    severity: str = Query(default="CRITICAL", description="NORMAL, MINOR, SERIOUS, CRITICAL"),
    limit: int = Query(default=20, description="Number of results")
):
    """Filter alerts by severity level"""
    events = get_events(limit=200)
    filtered = [e for e in events if e["level"].upper() == severity.upper()]
    return {
        "severity": severity.upper(),
        "count": len(filtered),
        "results": filtered[:limit]
    }


@app.get("/stats")
def get_stats():
    """Aggregate statistics — incident distribution and average severity score"""
    events = get_events(limit=500)

    if not events:
        return {
            "total_events": 0,
            "incident_distribution": {},
            "average_score": 0,
            "max_score": 0,
            "alert_rate_percent": 0
        }

    total = len(events)
    scores = [e["score"] for e in events]
    levels = [e["level"] for e in events]
    distribution = dict(Counter(levels))
    non_normal = sum(1 for l in levels if l != "NORMAL")

    return {
        "total_events": total,
        "incident_distribution": distribution,
        "average_score": round(sum(scores) / total, 2),
        "max_score": max(scores),
        "alert_rate_percent": round((non_normal / total) * 100, 2)
    }