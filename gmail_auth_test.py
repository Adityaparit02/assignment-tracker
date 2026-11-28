import os.path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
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

            Flow = InstalledAppFlow.from_client_secrets_file(
                "credentials/credentials.json",
                SCOPES
            )

            CredentialsObject = Flow.run_local_server(
                port=0
            )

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


def main():

    Service = GetGmailService()

    Profile = Service.users().getProfile(
        userId="me"
    ).execute()

    print()
    print("=" * 50)
    print("       GMAIL CONNECTION SUCCESS")
    print("=" * 50)

    print("Connected Gmail :", Profile["emailAddress"])

    print("=" * 50)
    print()


if __name__ == "__main__":
    main()