"""
alerts.py

Sends alert email to family using simple Gmail SMTP.
This is easier than SendGrid and works for Kaggle/Prototype demos.
"""

import smtplib
from email.mime.text import MIMEText
from datetime import datetime


# --- CONFIGURATION ---

GMAIL_USER = "anshumanjhacse@gmail.com"       # Replace with your Gmail

TO_EMAIL = "jhaa5@vcu.edu"    # Who gets alerted


def notify_family(message: str, patient_id: str = "Anonymous"):
    """
    Sends a simple email alert using Gmail's SMTP server.

    Args:
        message (str): The health alert content.
        patient_id (str): Optional patient ID or name.
    """
    subject = f"🚨 Health Alert for {patient_id}"
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    body = f"""
    ⚠️ ALERT: Health Risk Detected
    -----------------------------
    Patient: {patient_id}
    Time: {timestamp}

    Message:
    {message}

    Please consult a doctor immediately.
    """

    try:
        msg = MIMEText(body)
        msg["Subject"] = subject
        msg["From"] = GMAIL_USER
        msg["To"] = TO_EMAIL

        server = smtplib.SMTP_SSL("smtp.gmail.com", 465)
        server.login(GMAIL_USER, GMAIL_PASS)
        server.sendmail(GMAIL_USER, TO_EMAIL, msg.as_string())
        server.quit()

        print("✅ Email alert sent successfully.")

    except Exception as e:
        print("❌ Failed to send email alert:", str(e))
