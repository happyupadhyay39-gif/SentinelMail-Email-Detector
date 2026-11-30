

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import re
import dns.resolver
import requests

app = FastAPI(title="SentinelMail Email Detector")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

def load_disposable_domains():
    url = "https://raw.githubusercontent.com/disposable/disposable-email-domains/master/domains.txt"
    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        return set(response.text.lower().splitlines())
    except requests.RequestException:
        return set()

DISPOSABLE_DOMAINS = load_disposable_domains()


@app.get("/")
def home():
    return {
        "message": "SentinelMail Email Detector API",
        "status": "Running Successfully",
        "endpoint": "/api/verify",
        "documentation": "/docs"
    }


@app.get("/api/verify")
def verify_email(email: str):
    email = email.strip().lower()

    if not re.match(
        r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$",
        email
    ):
        return {
            "email": email,
            "is_valid": False,
            "reason": "Invalid Format"
        }

    domain = email.split("@")[1]

    if domain in DISPOSABLE_DOMAINS:
        return {
            "email": email,
            "is_valid": False,
            "reason": "Disposable Email Detected"
        }

    try:
        records = dns.resolver.resolve(domain, "MX")

        if not records:
            raise Exception("No MX records")

    except Exception:
        return {
            "email": email,
            "is_valid": False,
            "reason": "No Mail Server (MX) Found"
        }

    return {
        "email": email,
        "is_valid": True,
        "reason": "Valid & Verified"
    }
