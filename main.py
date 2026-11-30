from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import re
import dns.resolver
import requests

app = FastAPI()
@app.get("/")
def home():
    return {
        "message": "SentinelMail Email Detector API",
        "status": "Running Successfully",
        "endpoint": "/api/verify",
        "documentation": "/docs"
    }

# Enable CORS so our HTML frontend can communicate with this backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict this to your actual website domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load domains once when the server starts
def load_disposable_domains():
    url = "https://raw.githubusercontent.com/disposable/disposable-email-domains/master/domains.txt"
    try:
        response = requests.get(url, timeout=5)
        return set(response.text.splitlines())
    except:
        return set()

DISPOSABLE_DOMAINS = load_disposable_domains()

def check_email_logic(email: str) -> dict:
    email = email.strip().lower()
    if not re.match(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$", email):
        return {"email": email, "is_valid": False, "reason": "Invalid Format"}
    
    domain = email.split('@')[1]
    if domain in DISPOSABLE_DOMAINS:
        return {"email": email, "is_valid": False, "reason": "Disposable Email Detected"}
    
    try:
        records = dns.resolver.resolve(domain, 'MX')
        if len(records) == 0: raise Exception()
    except:
        return {"email": email, "is_valid": False, "reason": "No Mail Server (MX) found"}
        
    return {"email": email, "is_valid": True, "reason": "Valid & Verified"}

# This creates the API endpoint
@app.get("/api/verify")
def verify_email(email: str):
    return check_email_logic(email)