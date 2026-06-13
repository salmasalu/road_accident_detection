from dotenv import load_dotenv
load_dotenv()
import os

# Camera
CAMERA_SOURCE = 0

# Detection
CONFIDENCE_THRESHOLD = 0.4
FRAME_SKIP = 5

# Incident thresholds
COLLISION_IOU_THRESHOLD = 0.2
STATIONARY_FRAMES_THRESHOLD = 10
SUDDEN_STOP_SPEED_THRESHOLD = 2.0

# Severity thresholds
SEVERITY_MINOR = 30
SEVERITY_SERIOUS = 70

# Alert
ALERT_COOLDOWN_SECONDS = 30
SEVERITY_ALERT_THRESHOLD = 50

# Email (from env)
EMAIL_SENDER = os.getenv("EMAIL_SENDER", "")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD", "")
EMAIL_RECEIVERS = os.getenv("EMAIL_RECEIVERS", "").split(",")

# Logging
LOG_FILE = "logs/events.csv"
SCREENSHOT_DIR = "logs/screenshots"

import os
os.makedirs("logs", exist_ok=True)
os.makedirs(SCREENSHOT_DIR, exist_ok=True)