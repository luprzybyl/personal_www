import os
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCOPES = [
    "https://www.googleapis.com/auth/analytics.edit",
    "https://www.googleapis.com/auth/analytics.readonly",
    "https://www.googleapis.com/auth/tagmanager.edit.containers",
    "https://www.googleapis.com/auth/tagmanager.publish",
    "https://www.googleapis.com/auth/tagmanager.readonly",
]
creds = Credentials.from_authorized_user_file(os.path.join(ROOT, '.ga-token.json'), scopes=SCOPES)

admin = build('analyticsadmin', 'v1beta', credentials=creds)
gtm = build('tagmanager', 'v2', credentials=creds)

print("== GA4 ==")
for acc in admin.accounts().list().execute().get('accounts', []):
    print("account:", acc['name'], acc.get('displayName'))
    props = admin.properties().list(filter=f"parent:{acc['name']}").execute().get('properties', [])
    for p in props:
        print("  property:", p['name'], p.get('displayName'))
        streams = admin.properties().dataStreams().list(parent=p['name']).execute().get('dataStreams', [])
        for d in streams:
            print("    stream:", d['name'], d.get('displayName'), d.get('webStreamData', {}).get('measurementId'))

print("== GTM ==")
for acc in gtm.accounts().list().execute().get('account', []):
    print("account:", acc['path'], acc['name'])
    for c in gtm.accounts().containers().list(parent=acc['path']).execute().get('container', []):
        print("  container:", c['path'], c['name'], c.get('publicId'))
