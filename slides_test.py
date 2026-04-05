from __future__ import print_function
import os.path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# Ja gribi kopēt template failu caur Drive API:
from googleapiclient.http import MediaIoBaseDownload

SCOPES = [
    "https://www.googleapis.com/auth/presentations",
    "https://www.googleapis.com/auth/drive"
]

def get_creds():
    creds = None

    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
            creds = flow.run_local_server(port=0)

        with open("token.json", "w") as token:
            token.write(creds.to_json())

    return creds

def main():
    creds = get_creds()

    slides_service = build("slides", "v1", credentials=creds)
    drive_service = build("drive", "v3", credentials=creds)

    # 1) TAVA TEMPLATE PREZENTĀCIJAS ID
    template_presentation_id = "IEVIETO_SAVU_TEMPLATE_ID"

    # 2) Uztaisa kopiju no template
    copied_file = drive_service.files().copy(
        fileId=template_presentation_id,
        body={"name": "Testa kopija no template"}
    ).execute()

    presentation_id = copied_file["id"]
    print("Jaunās prezentācijas ID:", presentation_id)

    # 3) Aizvieto placeholder tekstus
    requests = [
        {
            "replaceAllText": {
                "containsText": {
                    "text": "{{TITLE}}",
                    "matchCase": True
                },
                "replaceText": "Mana jaunā prezentācija"
            }
        },
        {
            "replaceAllText": {
                "containsText": {
                    "text": "{{SUBTITLE}}",
                    "matchCase": True
                },
                "replaceText": "Tests caur Google Slides API"
            }
        }
    ]

    body = {"requests": requests}
    response = slides_service.presentations().batchUpdate(
        presentationId=presentation_id,
        body=body
    ).execute()

    print("Batch update pabeigts.")
    print("Atver:")
    print(f"https://docs.google.com/presentation/d/{presentation_id}/edit")

if __name__ == "__main__":
    main()
