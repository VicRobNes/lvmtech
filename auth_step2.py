#!/usr/bin/env python3
"""
GCP Authentication — Step 2: Exchange the auth code for credentials.
Usage: python3 auth_step2.py "<redirect_url_from_browser>"
"""
import json
import sys
import os
from pathlib import Path
from urllib.parse import urlparse, parse_qs
import requests

CLIENT_ID = "764086051850-6qr4p6gpi6hn506pt8ejuq83di341hur.apps.googleusercontent.com"
CLIENT_SECRET = "d-FL95Q19q7MQmFpd7hHD0Ty"
REDIRECT_URI = "http://localhost:8085"
TOKEN_URI = "https://oauth2.googleapis.com/token"

SCOPES = [
    "https://www.googleapis.com/auth/cloud-platform",
    "https://www.googleapis.com/auth/compute",
    "https://www.googleapis.com/auth/bigquery",
    "https://www.googleapis.com/auth/devstorage.full_control",
    "https://www.googleapis.com/auth/sqlservice.admin",
]

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 auth_step2.py \"<full_redirect_url>\"")
        print("  or:  python3 auth_step2.py \"<authorization_code>\"")
        sys.exit(1)

    arg = sys.argv[1].strip()

    # Extract auth code from URL or use directly
    if arg.startswith("http"):
        parsed = urlparse(arg)
        params = parse_qs(parsed.query)
        if "code" not in params:
            print("ERROR: No 'code' parameter found in the URL.")
            print(f"URL params found: {list(params.keys())}")
            sys.exit(1)
        code = params["code"][0]
    else:
        code = arg

    print(f"Got authorization code: {code[:20]}...")

    # Load PKCE verifier from step 1
    state_file = Path.home() / ".config" / "gcloud" / "_oauth_state.json"
    verifier = None
    if state_file.exists():
        with open(state_file) as f:
            verifier = json.load(f).get("verifier")

    # Exchange code for tokens
    token_data = {
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "code": code,
        "grant_type": "authorization_code",
        "redirect_uri": REDIRECT_URI,
    }
    if verifier:
        token_data["code_verifier"] = verifier

    print("Exchanging code for tokens...")
    resp = requests.post(TOKEN_URI, data=token_data)

    if resp.status_code != 200:
        print(f"ERROR: Token exchange failed ({resp.status_code})")
        print(resp.text)
        sys.exit(1)

    tokens = resp.json()

    if "refresh_token" not in tokens:
        print("ERROR: No refresh_token in response. Try revoking access and re-running step 1.")
        print(f"Response: {json.dumps(tokens, indent=2)}")
        sys.exit(1)

    # Save as Application Default Credentials
    adc_dir = Path.home() / ".config" / "gcloud"
    adc_dir.mkdir(parents=True, exist_ok=True)
    adc_path = adc_dir / "application_default_credentials.json"

    creds_data = {
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "refresh_token": tokens["refresh_token"],
        "type": "authorized_user",
    }

    with open(adc_path, "w") as f:
        json.dump(creds_data, f, indent=2)
    os.chmod(adc_path, 0o600)

    # Clean up state file
    if state_file.exists():
        state_file.unlink()

    print(f"\nCredentials saved to: {adc_path}")

    # Validate
    print("\nValidating GCP access...")
    try:
        from google.auth import default as auth_default
        from google.auth.transport.requests import Request

        os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = str(adc_path)
        credentials, project = auth_default(scopes=SCOPES)
        credentials.refresh(Request())
        print(f"  Authenticated as: {getattr(credentials, 'service_account_email', 'user account')}")
        print(f"  Token valid: {credentials.valid}")
        print()
        print("=" * 60)
        print("  SUCCESS! GCP access is configured.")
        print("=" * 60)
    except Exception as e:
        print(f"  Warning during validation: {e}")
        print("  Credentials were saved — they may still work.")

    return 0

if __name__ == "__main__":
    sys.exit(main())
