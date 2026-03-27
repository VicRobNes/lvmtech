#!/usr/bin/env python3
"""
GCP Authentication — Step 1: Generate auth URL.
Run this, then open the printed URL in your browser.
After signing in, Google will redirect to localhost (which will fail to load).
Copy the FULL URL from your browser's address bar and pass it to step 2.
"""
import json
import sys
import os
import hashlib
import base64
import secrets
from pathlib import Path
from urllib.parse import urlencode

CLIENT_ID = "764086051850-6qr4p6gpi6hn506pt8ejuq83di341hur.apps.googleusercontent.com"
CLIENT_SECRET = "d-FL95Q19q7MQmFpd7hHD0Ty"
REDIRECT_URI = "http://localhost:8085"

SCOPES = [
    "https://www.googleapis.com/auth/cloud-platform",
    "https://www.googleapis.com/auth/compute",
    "https://www.googleapis.com/auth/bigquery",
    "https://www.googleapis.com/auth/devstorage.full_control",
    "https://www.googleapis.com/auth/sqlservice.admin",
]

# Generate PKCE verifier and challenge
verifier = secrets.token_urlsafe(64)
challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b'=').decode()

# Save verifier for step 2
state_dir = Path.home() / ".config" / "gcloud"
state_dir.mkdir(parents=True, exist_ok=True)
state_file = state_dir / "_oauth_state.json"
with open(state_file, "w") as f:
    json.dump({"verifier": verifier}, f)

params = {
    "client_id": CLIENT_ID,
    "redirect_uri": REDIRECT_URI,
    "response_type": "code",
    "scope": " ".join(SCOPES),
    "access_type": "offline",
    "prompt": "consent",
    "code_challenge": challenge,
    "code_challenge_method": "S256",
}

auth_url = f"https://accounts.google.com/o/oauth2/auth?{urlencode(params)}"

print("=" * 60)
print("  GCP Authentication — Step 1")
print("=" * 60)
print()
print("Open this URL in your browser:")
print()
print(auth_url)
print()
print("After you sign in and authorize, the browser will try to")
print("redirect to localhost:8085 — the page WON'T LOAD (that's OK).")
print()
print("Copy the FULL URL from your browser's address bar.")
print("It will look like: http://localhost:8085/?state=...&code=...&scope=...")
print()
print("Then paste it here (or give it to Claude).")
