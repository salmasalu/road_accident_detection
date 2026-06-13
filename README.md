# Road Accident Detection & Emergency Alert System

A real-time computer vision system that detects road accidents from live camera feeds, scores incident severity, and automatically sends email alerts to emergency services.

## Problem It Solves

CCTV cameras exist everywhere but require human monitoring. This system makes cameras intelligent — detecting accident patterns automatically and alerting emergency services within seconds, reducing response time from minutes to seconds.

## Features

- Real-time person and vehicle detection using YOLOv8n
- Multi-frame object tracking with unique ID assignment
- Incident detection: collision, stationary person, sudden stop
- Severity scoring engine (0–100) with plain-English explanation
- Automatic multi-recipient email alerts with incident screenshot
- Live Streamlit dashboard with camera ID and location overlay
- CSV event logging for incident history

## Tech Stack

- YOLOv8n — object detection, CPU optimized
- OpenCV — video capture and frame processing
- Streamlit — live monitoring dashboard
- smtplib — automated email alerts
- Python 3.10

## How It Works

Camera Feed → Detection → Tracking → Incident Analysis → Severity Score → Alert

Collision detected when vehicle bounding boxes overlap. Person on road detected when a person remains stationary for N frames. Sudden stop detected when vehicle speed drops to zero. All signals combine into a severity score with a plain-English reason string.

## Setup

```bash
git clone https://github.com/salmasalu/road_accident_detection
cd road_accident_detection
pip install -r requirements.txt
python main.py
```

For Streamlit dashboard:
```bash
streamlit run dashboard.py
```

## Configuration

Edit `config.py`:
- `CAMERA_SOURCE` — 0 for webcam, RTSP URL for IP camera
- `EMAIL_RECEIVERS` — list of alert recipient emails
- `SEVERITY_ALERT_THRESHOLD` — minimum score to trigger alert

## Real World Deployment

Replace camera source with any RTSP stream:
```python
CAMERA_SOURCE = "rtsp://camera-ip/stream"
```

Runs identically on any server connected to CCTV infrastructure. Alert emails fire automatically to configured receivers — police station, ambulance, control room.

## Project Structure

road_accident_detection/
├── config.py
├── detector.py
├── tracker.py
├── incident_analyzer.py
├── severity_engine.py
├── alert.py
├── dashboard.py
├── main.py
└── logs/

## Author

Ummusalma P T| AI/ML Engineer  
github.com/salmasalu  
linkedin.com/in/ummusalma-p-t