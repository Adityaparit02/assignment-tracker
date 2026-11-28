import os.path
import base64

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build


SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly"
]


def GetGmailService():

    CredentialsObject = None

    TokenFile = "tokens/test_token.json"

    if os.path.exists(TokenFile):

        CredentialsObject = Credentials.from_authorized_user_file(
            TokenFile,
            SCOPES
        )

    if not CredentialsObject or not CredentialsObject.valid:

        if (
            CredentialsObject
            and CredentialsObject.expired
            and CredentialsObject.refresh_token
        ):

            CredentialsObject.refresh(Request())

        else:

            print("Authentication required.")
            return None

        with open(TokenFile, "w") as Token:

            Token.write(
                CredentialsObject.to_json()
            )

    Service = build(
        "gmail",
        "v1",
        credentials=CredentialsObject
    )

    return Service


def GetMessageBody(Service, MessageID):

    Message = Service.users().messages().get(
        userId="me",
        id=MessageID,
        format="full"
    ).execute()

    Payload = Message["payload"]

    Body = ""

    if "parts" in Payload:

        for Part in Payload["parts"]:

            if Part["mimeType"] == "text/plain":

                Data = Part["body"].get("data")

                if Data:

                    Body = base64.urlsafe_b64decode(
                        Data
                    ).decode(
                        "utf-8"
                    )

                    break

    else:

        Data = Payload["body"].get("data")

        if Data:

            Body = base64.urlsafe_b64decode(
                Data
            ).decode(
                "utf-8"
            )

    return Body


def main():

    Service = GetGmailService()

    if Service is None:
        return

    MessageID = "19fd75740b94d32a"

    Body = GetMessageBody(
        Service,
        MessageID
    )

    print()
    print("=" * 70)
    print("                 ASSIGNMENT EMAIL")
    print("=" * 70)

    print(Body)

    print("=" * 70)


if __name__ == "__main__":
    main()