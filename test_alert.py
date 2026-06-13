from alert import AlertManager
import config

alert = AlertManager(
    email_sender=config.EMAIL_SENDER,
    email_password=config.EMAIL_PASSWORD,
    email_receivers=config.EMAIL_RECEIVERS,
    alert_threshold=0,  # force trigger
    cooldown_seconds=0
)

test_data = {
    "score": 95,
    "level": "CRITICAL",
    "reason_str": "TEST COLLISION",
    "camera_id": "TEST_CAM",
    "location": "Test Location"
}

alert.send_alert(test_data)