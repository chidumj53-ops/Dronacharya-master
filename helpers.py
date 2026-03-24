import os
import requests
import json
import pandas as pd
from flask import redirect, render_template, request, session
from functools import wraps
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


# -------------------- APOLOGY FUNCTION --------------------

def apology(message, code=400):
    def escape(s):
        for old, new in [
            ("-", "--"), (" ", "-"), ("_", "__"),
            ("?", "~q"), ("%", "~p"), ("#", "~h"),
            ("/", "~s"), ("\"", "''")
        ]:
            s = s.replace(old, new)
        return s

    return render_template("apology.html",
                           top=code,
                           bottom=escape(message)), code


# -------------------- LOGIN REQUIRED DECORATOR --------------------

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get("user_id") is None:
            return redirect("/login")
        return f(*args, **kwargs)
    return decorated_function


# -------------------- PASSWORD CHECK --------------------

def password_check(ps):
    """
    Password must contain:
    - At least 8 characters
    - At least one uppercase
    - At least one lowercase
    - At least one digit
    """

    if not ps or len(ps) < 8:
        return False

    has_upper = any(c.isupper() for c in ps)
    has_lower = any(c.islower() for c in ps)
    has_digit = any(c.isdigit() for c in ps)

    return has_upper and has_lower and has_digit


# -------------------- TRACK USER LOCATION --------------------

def user_tracked_location():
    try:
        request_url = 'https://geolocation-db.com/json/'
        response = requests.get(request_url, timeout=5)
        result = response.json()

        lat = result.get("latitude")
        lon = result.get("longitude")

        return [lat, lon]

    except Exception as e:
        print("Location API Error:", e)
        return None


# -------------------- INPUT LOCATION COORDS (Not Implemented) --------------------

def input_location_coords(l):
    # Not implemented
    return None


# -------------------- SEND EMAIL NOTIFICATION --------------------

def send_notification_email(sender_email, sender_password,
                            recipient_email, name, email, visit_time):

    try:
        smtp_server = 'smtp.gmail.com'
        smtp_port = 587

        subject = 'Website Visit Notification'
        body = f"""Hello,

Your website has a new visitor.

Visitor Name: {name}
Visitor Email: {email}
Visit Time: {visit_time}

Regards,
Dronacharya System
"""

        message = MIMEMultipart()
        message['From'] = sender_email
        message['To'] = recipient_email
        message['Subject'] = subject

        message.attach(MIMEText(body, 'plain'))

        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            server.login(sender_email, sender_password)
            server.sendmail(sender_email,
                            recipient_email,
                            message.as_string())

        print("Notification email sent successfully.")

    except Exception as e:
        print("Email sending failed:", e)