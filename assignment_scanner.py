import os.path
import re
from datetime import datetime

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

from config import BATCHES, TOKEN_FILE, DATABASE_FILE


SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly"
]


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

            print("Authentication required.")

            return None

        with open(TOKEN_FILE, "w") as Token:

            Token.write(
                CredentialsObject.to_json()
            )

    Service = build(
        "gmail",
        "v1",
        credentials=CredentialsObject
    )

    return Service


def GetBatchFromSubject(Subject):

    for BatchName, Details in BATCHES.items():

        Keyword = Details["subject_keyword"]

        if Keyword.lower() in Subject.lower():

            return BatchName

    return None


def ExtractAssignmentName(Subject):

    Match = re.search(
        r"Assignment\s*-\s*(.+)",
        Subject,
        re.IGNORECASE
    )

    if Match:

        return Match.group(1).strip()

    return Subject


def GetAssignmentMessages(Service):

    Messages = []

    for BatchName, Details in BATCHES.items():

        Sender = Details["sender"]

        Keyword = Details["subject_keyword"]

        Query = (
            f"from:{Sender} "
            f'subject:"{Keyword}"'
        )

        print()
        print("Searching:", BatchName)
        print("Query   :", Query)

        Result = Service.users().messages().list(
            userId="me",
            q=Query,
            maxResults=100
        ).execute()

        BatchMessages = Result.get(
            "messages",
            []
        )

        for Message in BatchMessages:

            Messages.append(
                Message["id"]
            )

    return Messages


def GetMessageDetails(Service, MessageID):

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

    Headers = Message["payload"]["headers"]

    Data = {
        "id": MessageID,
        "thread_id": Message["threadId"],
        "from": "",
        "subject": "",
        "date": ""
    }

    for Header in Headers:

        Name = Header["name"]
        Value = Header["value"]

        if Name == "From":
            Data["from"] = Value

        elif Name == "Subject":
            Data["subject"] = Value

        elif Name == "Date":
            Data["date"] = Value

    return Data


def main():

    Service = GetGmailService()

    if Service is None:

        return

    MessageIDs = GetAssignmentMessages(
        Service
    )

    print()
    print("=" * 70)
    print("                 ASSIGNMENTS FOUND")
    print("=" * 70)

    SeenThreads = set()

    for MessageID in MessageIDs:

        Message = GetMessageDetails(
            Service,
            MessageID
        )

        ThreadID = Message["thread_id"]

        if ThreadID in SeenThreads:

            continue

        SeenThreads.add(ThreadID)

        Batch = GetBatchFromSubject(
            Message["subject"]
        )

        AssignmentName = ExtractAssignmentName(
            Message["subject"]
        )

        print()
        print("-" * 70)

        print("Batch       :", Batch)
        print("Assignment  :", AssignmentName)
        print("Subject     :", Message["subject"])
        print("Received    :", Message["date"])
        print("Thread ID   :", ThreadID)
        print("Message ID  :", Message["id"])

    print()
    print("=" * 70)


if __name__ == "__main__":
    main()