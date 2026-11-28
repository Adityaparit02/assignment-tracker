import os.path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from google.auth.exceptions import RefreshError


# ============================================================
# GMAIL PERMISSION
# ============================================================

SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly"
]


# ============================================================
# GET GMAIL SERVICE
# ============================================================

def GetGmailService():

    TokenFile = "tokens/test_token.json"

    CredentialsObject = None

    # ========================================================
    # LOAD EXISTING TOKEN
    # ========================================================

    if os.path.exists(
        TokenFile
    ):

        CredentialsObject = (
            Credentials.from_authorized_user_file(
                TokenFile,
                SCOPES
            )
        )

    # ========================================================
    # VALID TOKEN
    # ========================================================

    if (
        CredentialsObject
        and CredentialsObject.valid
    ):

        return build(
            "gmail",
            "v1",
            credentials=CredentialsObject
        )

    # ========================================================
    # TRY REFRESH
    # ========================================================

    if (
        CredentialsObject
        and CredentialsObject.expired
        and CredentialsObject.refresh_token
    ):

        try:

            CredentialsObject.refresh(
                Request()
            )

        except RefreshError:

            print()
            print(
                "Batch 1 Gmail authentication expired "
                "or was revoked."
            )

            print(
                "Starting fresh Google authentication..."
            )

            print()

            CredentialsObject = None

    # ========================================================
    # FRESH GOOGLE LOGIN
    # ========================================================

    if not CredentialsObject:

        Flow = InstalledAppFlow.from_client_secrets_file(

            "credentials/credentials.json",

            SCOPES

        )

        CredentialsObject = (
            Flow.run_local_server(
                port=0
            )
        )

    # ========================================================
    # SAVE TOKEN
    # ========================================================

    os.makedirs(
        os.path.dirname(TokenFile),
        exist_ok=True
    )

    with open(
        TokenFile,
        "w"
    ) as Token:

        Token.write(
            CredentialsObject.to_json()
        )

    # ========================================================
    # CREATE SERVICE
    # ========================================================

    Service = build(
        "gmail",
        "v1",
        credentials=CredentialsObject
    )

    return Service


# ============================================================
# TEST CONNECTION
# ============================================================

def main():

    Service = GetGmailService()

    Profile = (
        Service
        .users()
        .getProfile(
            userId="me"
        )
        .execute()
    )

    print()

    print(
        "=" * 50
    )

    print(
        "       BATCH 1 GMAIL CONNECTION"
    )

    print(
        "=" * 50
    )

    print(
        "Connected Gmail :",
        Profile["emailAddress"]
    )

    print(
        "=" * 50
    )

    print()


# ============================================================
# PROGRAM ENTRY POINT
# ============================================================

if __name__ == "__main__":

    main()