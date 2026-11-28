import os.path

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


def GetMessages(Service):

    Results = Service.users().messages().list(
        userId="me",
        maxResults=10
    ).execute()

    Messages = Results.get("messages", [])

    return Messages


def GetMessage(Service, MessageID):

    Message = Service.users().messages().get(
        userId="me",
        id=MessageID,
        format="metadata",
        metadataHeaders=[
            "From",
            "Subject",
            "Date"
        ]
    ).execute()

    return Message


def main():

    Service = GetGmailService()

    if Service is None:

        print("Gmail authentication failed.")

        return

    Messages = GetMessages(Service)

    print()
    print("=" * 70)
    print("                    RECENT EMAILS")
    print("=" * 70)

    for Message in Messages:

        MessageID = Message["id"]

        Email = GetMessage(
            Service,
            MessageID
        )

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

        print("Sender   :", Sender)
        print("Subject  :", Subject)
        print("Date     :", Date)
        print("Thread ID:", Email["threadId"])
        print("Message ID:", MessageID)

    print()
    print("=" * 70)


if __name__ == "__main__":
    main()