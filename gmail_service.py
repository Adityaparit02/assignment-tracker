import os.path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

from config import ACCOUNTS


SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly"
]


def GetGmailService(AccountName):

    Account = ACCOUNTS[AccountName]

    TokenFile = Account["token"]

    CredentialsObject = None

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

            raise Exception(
                f"Authentication required for {AccountName}"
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