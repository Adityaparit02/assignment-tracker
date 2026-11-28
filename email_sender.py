import os
import base64

from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

from config import SEND_ACCOUNT, RECIPIENTS


SCOPES = [
    "https://www.googleapis.com/auth/gmail.send"
]


# ============================================================
# GET SENDER GMAIL SERVICE
# ============================================================

def GetSenderService():

    TokenFile = SEND_ACCOUNT[
        "token"
    ]

    CredentialsObject = None

    # --------------------------------------------------------
    # LOAD TOKEN
    # --------------------------------------------------------

    if os.path.exists(
        TokenFile
    ):

        CredentialsObject = (
            Credentials.from_authorized_user_file(
                TokenFile,
                SCOPES
            )
        )

    # --------------------------------------------------------
    # TOKEN NOT FOUND
    # --------------------------------------------------------

    if not CredentialsObject:

        raise Exception(
            "Sender authentication required."
        )

    # --------------------------------------------------------
    # REFRESH TOKEN
    # --------------------------------------------------------

    if not CredentialsObject.valid:

        if (
            CredentialsObject.expired
            and CredentialsObject.refresh_token
        ):

            CredentialsObject.refresh(
                Request()
            )

            with open(
                TokenFile,
                "w"
            ) as Token:

                Token.write(
                    CredentialsObject.to_json()
                )

        else:

            raise Exception(
                "Sender authentication expired. "
                "Run email_auth.py again."
            )

    # --------------------------------------------------------
    # BUILD SERVICE
    # --------------------------------------------------------

    return build(
        "gmail",
        "v1",
        credentials=CredentialsObject
    )


# ============================================================
# CREATE HTML EMAIL
# ============================================================

def CreateMessage(
    Recipient,
    Subject,
    Body
):

    Message = MIMEMultipart(
        "alternative"
    )

    Message["To"] = Recipient

    Message["From"] = SEND_ACCOUNT[
        "email"
    ]

    Message["Subject"] = Subject

    PlainText = MIMEText(
        "Please view this email in an HTML-compatible email client.",
        "plain",
        "utf-8"
    )

    HTML = MIMEText(
        Body,
        "html",
        "utf-8"
    )

    Message.attach(
        PlainText
    )

    Message.attach(
        HTML
    )

    RawMessage = (
        base64
        .urlsafe_b64encode(
            Message.as_bytes()
        )
        .decode()
    )

    return {
        "raw": RawMessage
    }


# ============================================================
# SEND ONE EMAIL
# ============================================================

def SendEmail(
    Service,
    Recipient,
    Subject,
    Body
):

    Message = CreateMessage(
        Recipient,
        Subject,
        Body
    )

    Result = (
        Service
        .users()
        .messages()
        .send(
            userId="me",
            body=Message
        )
        .execute()
    )

    return Result


# ============================================================
# SEND TO ALL RECIPIENTS
# ============================================================

def SendToAll(
    Subject,
    Body
):

    Service = GetSenderService()

    SentCount = 0

    FailedRecipients = []

    print()

    print(
        "Sending report to:"
    )

    print()

    for Recipient in RECIPIENTS:

        try:

            Result = SendEmail(
                Service,
                Recipient,
                Subject,
                Body
            )

            SentCount += 1

            print(
                f"✓ Sent to: {Recipient}"
            )

        except Exception as Error:

            FailedRecipients.append(
                (
                    Recipient,
                    str(Error)
                )
            )

            print(
                f"✗ Failed: {Recipient}"
            )

            print(
                f"  Error: {Error}"
            )

    print()

    print(
        f"Emails sent: {SentCount}"
    )

    print(
        f"Emails failed: {len(FailedRecipients)}"
    )

    return (
        SentCount,
        FailedRecipients
    )