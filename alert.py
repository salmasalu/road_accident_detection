import smtplib
import os
import time
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.image import MIMEImage


class AlertManager:
    def __init__(
        self,
        email_sender,
        email_password,
        email_receivers,
        alert_threshold=70,
        cooldown_seconds=30
    ):
        self.email_sender = email_sender
        self.email_password = email_password
        self.email_receivers = email_receivers
        self.alert_threshold = alert_threshold
        self.cooldown_seconds = cooldown_seconds
        self.last_alert_time = 0

    def should_alert(self, score):
        if score < self.alert_threshold:
            return False
        if time.time() - self.last_alert_time < self.cooldown_seconds:
            return False
        return True

    def send_alert(self, severity_result, screenshot_path=None):
        if not self.should_alert(severity_result["score"]):
            return False

        try:
            body = f"""
ROAD ACCIDENT DETECTED

Camera ID      : {severity_result.get('camera_id', 'Unknown')}
Location       : {severity_result.get('location', 'Unknown')}
Severity Level : {severity_result.get('level', 'Unknown')}
Severity Score : {severity_result.get('score', 0)}/100
Reason         : {severity_result.get('reason_str', 'No reason')}
Time           : {time.strftime('%Y-%m-%d %H:%M:%S')}
"""

            with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
                server.login(self.email_sender, self.email_password)

                for receiver in self.email_receivers:
                    msg = MIMEMultipart()
                    msg["Subject"] = f"🚨 ACCIDENT ALERT - {severity_result.get('level')} ({severity_result.get('score')})"
                    msg["From"] = self.email_sender
                    msg["To"] = receiver

                    msg.attach(MIMEText(body, "plain"))

                    if screenshot_path and os.path.exists(screenshot_path):
                        with open(screenshot_path, "rb") as f:
                            img = MIMEImage(f.read())
                            img.add_header(
                                "Content-Disposition",
                                "attachment",
                                filename=os.path.basename(screenshot_path)
                            )
                            msg.attach(img)

                    server.sendmail(
                        self.email_sender,
                        receiver,
                        msg.as_string()
                    )
                    print(f"📧 Alert sent to {receiver}")

            self.last_alert_time = time.time()
            print("✅ Alert sent successfully")
            return True

        except Exception as e:
            print(f"❌ Alert failed: {e}")
            return False