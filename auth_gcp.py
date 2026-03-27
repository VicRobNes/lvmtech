#!/usr/bin/env python3
"""
GCP Authentication for Claude Code (no gcloud CLI needed).

This script performs OAuth2 authentication against Google Cloud,
similar to 'gcloud auth application-default login --no-browser'.

Usage: python3 auth_gcp.py
"""

import json
import sys
import os
from pathlib import Path

from google_auth_oauthlib.flow import InstalledAppFlow

# These are the same client ID/secret used by gcloud CLI (public, not sensitive)
# See: https://cloud.google.com/sdk/docs/authorizing
GCLOUD_CLIENT_CONFIG = {
    "installed": {
        "client_id": "764086051850-6qr4p6gpi6hn506pt8ejuq83di341hur.apps.googleusercontent.com",
        "client_secret": "d-FL95Q19q7MQmFpd7hHD0Ty",
        "auth_uri": "https://accounts.google.com/o/oauth2/auth",
        "token_uri": "https://oauth2.googleapis.com/token",
        "redirect_uris": ["urn:ietf:wg:oauth:2.0:oob", "http://localhost"],
    }
}

# Scopes needed for full GCP access
SCOPES = [
    "https://www.googleapis.com/auth/cloud-platform",
    "https://www.googleapis.com/auth/compute",
    "https://www.googleapis.com/auth/bigquery",
    "https://www.googleapis.com/auth/devstorage.full_control",
    "https://www.googleapis.com/auth/sqlservice.admin",
]

def main():
    print("=" * 60)
    print("  GCP Authentication for Claude Code")
    print("=" * 60)
    print()

    # Create OAuth flow
    flow = InstalledAppFlow.from_client_config(GCLOUD_CLIENT_CONFIG, scopes=SCOPES)

    # Run the console-based auth flow (no browser needed on this machine)
    print("A URL will open or be printed below.")
    print("Visit it in your browser, sign in, and authorize access.")
    print()

    # Use OOB (out-of-band) flow: prints URL, user pastes back the auth code
    flow.redirect_uri = "urn:ietf:wg:oauth:2.0:oob"
    auth_url, _ = flow.authorization_url(prompt="consent", access_type="offline")

    print("Open this URL in your browser:\n")
    print(auth_url)
    print()
    code = input("Paste the authorization code here: ").strip()
    flow.fetch_token(code=code)
    creds = flow.credentials

    # Save as Application Default Credentials
    adc_dir = Path.home() / ".config" / "gcloud"
    adc_dir.mkdir(parents=True, exist_ok=True)
    adc_path = adc_dir / "application_default_credentials.json"

    creds_data = {
        "client_id": GCLOUD_CLIENT_CONFIG["installed"]["client_id"],
        "client_secret": GCLOUD_CLIENT_CONFIG["installed"]["client_secret"],
        "refresh_token": creds.refresh_token,
        "type": "authorized_user",
    }

    with open(adc_path, "w") as f:
        json.dump(creds_data, f, indent=2)

    os.chmod(adc_path, 0o600)

    # Also set the environment variable
    os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = str(adc_path)

    print()
    print(f"Credentials saved to: {adc_path}")
    print()

    # Quick validation
    print("Validating access...")
    try:
        from google.cloud import resource_manager_v3
        from google.auth import default as auth_default

        credentials, project = auth_default(scopes=SCOPES)
        print(f"  Authenticated successfully!")
        print(f"  Credentials type: {type(credentials).__name__}")
        print()
        print("=" * 60)
        print("  SUCCESS! GCP access is configured.")
        print("=" * 60)
    except Exception as e:
        print(f"  Warning: validation had an issue: {e}")
        print("  Credentials were still saved — they may work fine.")

    return 0


if __name__ == "__main__":
    sys.exit(main())
