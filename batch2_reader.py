import os.path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build


SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly"
]

TOKEN_FILE = "tokens/python_ml_token.json"


def GetGmailService():

    CredentialsObject = None

    if os.path.exists(TOKEN_FILE):

        CredentialsObject = Credentials.from_authorized_user_file(
            TOKEN_FILE,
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

        with open(TOKEN_FILE, "w") as Token:

            Token.write(
                CredentialsObject.to_json()
            )

    return build(
        "gmail",
        "v1",
        credentials=CredentialsObject
    )


def main():

    Service = GetGmailService()

    Query = '"Assignment - 49"'

    Result = Service.users().messages().list(
        userId="me",
        q=Query,
        maxResults=20
    ).execute()

    Messages = Result.get(
        "messages",
        []
    )

    print()
    print("=" * 70)
    print("              SEARCH RESULT")
    print("=" * 70)

    if not Messages:

        print()
        print("Assignment 49 was not found.")
        print()

    for Message in Messages:

        Email = Service.users().messages().get(
            userId="me",
            id=Message["id"],
            format="metadata",
            metadataHeaders=[
                "From",
                "To",
                "Subject",
                "Date"
            ]
        ).execute()

        Headers = Email["payload"]["headers"]

        Sender = ""
        Subject = ""
        Date = ""

        for Header in Headers:

            if Header["name"] == "From":
                Sender = Header["value"]

            elif Header["name"] == "Subject":
                Subject = Header["value"]

            elif Header["name"] == "Date":
                Date = Header["value"]

        print()
        print("-" * 70)

        print("Sender    :", Sender)
        print("Subject   :", Subject)
        print("Date      :", Date)
        print("Thread ID :", Email["threadId"])
        print("Message ID:", Message["id"])

    print()
    print("=" * 70)


if __name__ == "__main__":
    main()