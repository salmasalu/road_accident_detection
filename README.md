# Road Accident Detection & Emergency Alert System

A real-time system that watches a video feed, detects vehicles and people using YOLOv8, and figures out when something dangerous is happening — a collision, a near-miss, someone stuck on the road, or a vehicle that stopped suddenly. When it spots something serious, it scores how bad it is and sends an email alert with a screenshot.

## Demo

**Live dashboard**
![Dashboard](assets/screenshot_dashboard.png)

**Uploading and analyzing a video**
![Video Detection](assets/screenshot_video_detection.png)

**Results after analysis**
![Analysis Summary](assets/screenshot_analysis_summary.png)

**API docs**
![API Docs](assets/screenshot_api.png)

## Why I built this

CCTV cameras are everywhere, but someone still has to watch them. This project makes the camera itself smart enough to notice when an accident happens and alert people immediately, instead of relying on someone to be watching at the right moment.

## What it does

- Detects cars, trucks, buses, motorcycles, bicycles, and people in each frame using YOLOv8n
- Tracks each object across frames so it can tell how fast things are moving
- Looks for four types of incidents:
  - Two vehicles overlapping (collision)
  - Two vehicles getting close fast (near-miss)
  - A person standing still on the road for too long
  - A vehicle that suddenly stops
- Turns these into a severity score (0-100) and a level: NORMAL, MINOR, SERIOUS, or CRITICAL
- Sends an email alert with a screenshot when something serious happens
- Saves every event to a database
- Has a dashboard with two tabs — one for live monitoring, one where you can upload a video and see it analyzed
- Has a small API so the data can be queried from other apps

## Tech used

- YOLOv8n for detection (fast enough to run on CPU)
- OpenCV for video handling
- Streamlit for the dashboard
- FastAPI for the API
- SQLite for storing events
- smtplib for email alerts

## How it fits together

Video (camera or upload) leads to YOLOv8 detecting objects, then the tracker follows them frame to frame, then the incident analyzer checks for collisions and near-misses, then the severity engine scores it, then it's saved to the database, an email alert goes out if it's serious, and everything shows up on the dashboard.

## Project files

- main.py - runs the live camera pipeline
- dashboard.py - the Streamlit app (live view + video upload)
- api.py - the FastAPI endpoints
- detector.py - wraps YOLOv8
- tracker.py - tracks objects and estimates speed
- incident_analyzer.py - the logic for collisions, near-misses, etc.
- severity_engine.py - turns incidents into a score
- alert.py - sends email alerts
- db.py - database functions
- config.py - all the settings and thresholds

## Running it

Clone the repo and install requirements:

    git clone https://github.com/salmasalu/road_accident_detection.git
    cd road_accident_detection
    pip install -r requirements.txt

Live camera:

    python main.py

Dashboard:

    streamlit run dashboard.py

API:

    python -m uvicorn api:app --reload

Then open http://127.0.0.1:8000/docs

To send email alerts, add your email and an app password in config.py.

## API endpoints

- GET / - health check
- GET /alerts - recent events
- GET /alerts/latest - most recent event
- GET /alerts/filter?severity=CRITICAL - filter by severity
- GET /stats - overall stats (averages, distribution, alert rate)

## What I'd add next

- Deploy it online so anyone can try it without setup
- Wrong-way vehicle detection
- Support for multiple cameras at once

## About me

Ummusalma P T

Email: salmasalu667@gmail.com
