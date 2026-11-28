import os

from google_auth_oauthlib.flow import InstalledAppFlow


SCOPES = [
    "https://www.googleapis.com/auth/gmail.send"
]


CREDENTIALS_FILE = (
    "credentials/credentials.json"
)

TOKEN_FILE = (
    "tokens/send_token.json"
)


def main():

    print()
    print("=" * 60)
    print("             SENDER GMAIL AUTHENTICATION")
    print("=" * 60)

    os.makedirs(
        "tokens",
        exist_ok=True
    )

    Flow = InstalledAppFlow.from_client_secrets_file(
        CREDENTIALS_FILE,
        SCOPES
    )

    CredentialsObject = Flow.run_local_server(
        port=0
    )

    with open(
        TOKEN_FILE,
        "w"
    ) as Token:

        Token.write(
            CredentialsObject.to_json()
        )

    print()
    print("=" * 60)
    print("             SENDER AUTHENTICATION SUCCESS")
    print("=" * 60)

    print()
    print(
        "Token saved to:",
        TOKEN_FILE
    )


if __name__ == "__main__":

    main()