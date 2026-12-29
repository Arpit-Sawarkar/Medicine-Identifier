import os
import smtplib
import ssl
from pathlib import Path
from email.message import EmailMessage
from dotenv import load_dotenv
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")
def send_otp_email(receiver_email, otp):
    sender_email = os.getenv("EMAIL_ADDRESS")
    app_password = os.getenv("EMAIL_APP_PASSWORD")
    if not sender_email or not app_password:
        print("Email credentials are missing from .env")
        return False
    try:
        message = EmailMessage()
        message["Subject"] = "Medicine Identifier - Password Reset OTP"
        message["From"] = sender_email
        message["To"] = receiver_email
        message.set_content(f"""
Hello,
Your OTP for resetting your Medicine Identifier password is:
{otp}
This OTP is valid for 5 minutes.
If you did not request this password reset, please ignore this email.
Regards,
Medicine Identifier Team""")
        context = ssl.create_default_context()
        with smtplib.SMTP("smtp.gmail.com", 587, timeout=30) as server:
            server.ehlo()
            server.starttls(context=context)
            server.ehlo()
            server.login(sender_email, app_password)
            server.send_message(message)
        print("OTP email sent successfully!")
        return True
    except Exception as error:
        print("Email Sending Error:", repr(error))
        return False
