"""OAuth loopback auth for GA4/GTM APIs. Saves token to .ga-token.json."""
import os
from google_auth_oauthlib.flow import InstalledAppFlow

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCOPES = [
    "https://www.googleapis.com/auth/analytics.edit",
    "https://www.googleapis.com/auth/analytics.readonly",
    "https://www.googleapis.com/auth/tagmanager.edit.containers",
    "https://www.googleapis.com/auth/tagmanager.edit.containerversions",
    "https://www.googleapis.com/auth/tagmanager.publish",
    "https://www.googleapis.com/auth/tagmanager.readonly",
]

flow = InstalledAppFlow.from_client_secrets_file(
    os.path.join(ROOT, ".ga-client-secret.json"), SCOPES
)
creds = flow.run_local_server(port=8901, open_browser=True, success_message="Auth OK. You can close this tab.")
with open(os.path.join(ROOT, ".ga-token.json"), "w") as f:
    f.write(creds.to_json())
print("saved .ga-token.json")
