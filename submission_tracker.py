import os
import re
import base64

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

from config import ACCOUNTS, GetDisplayBatchName
from database import GetConnection


SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly"
]


# ============================================================
# GMAIL SERVICE
# ============================================================

def GetGmailService(AccountName):

    Account = ACCOUNTS[AccountName]

    TokenFile = Account["token"]

    CredentialsObject = None

    if os.path.exists(TokenFile):

        CredentialsObject = (
            Credentials.from_authorized_user_file(
                TokenFile,
                SCOPES
            )
        )

    if not CredentialsObject or not CredentialsObject.valid:

        if (
            CredentialsObject
            and CredentialsObject.expired
            and CredentialsObject.refresh_token
        ):

            CredentialsObject.refresh(
                Request()
            )

        else:

            raise Exception(
                f"Authentication required for {AccountName}"
            )

        with open(
            TokenFile,
            "w"
        ) as Token:

            Token.write(
                CredentialsObject.to_json()
            )

    return build(
        "gmail",
        "v1",
        credentials=CredentialsObject
    )


# ============================================================
# DATABASE
# ============================================================

def GetAssignments():

    Connection = GetConnection()

    Cursor = Connection.cursor()

    Cursor.execute("""
        SELECT
            id,
            batch,
            assignment_name,
            account,
            thread_id,
            deadline,
            submitted_at,
            status
        FROM assignments
        ORDER BY id
    """)

    Assignments = Cursor.fetchall()

    Connection.close()

    return Assignments


# ============================================================
# EMAIL HEADER
# ============================================================

def GetHeader(
    Message,
    HeaderName
):

    Headers = (
        Message
        .get("payload", {})
        .get("headers", [])
    )

    for Header in Headers:

        if (
            Header["name"].lower()
            == HeaderName.lower()
        ):

            return Header["value"]

    return ""


# ============================================================
# DECODE EMAIL BODY
# ============================================================

def DecodeBody(Data):

    if not Data:

        return ""

    try:

        Padding = (
            "="
            * (
                -len(Data) % 4
            )
        )

        return base64.urlsafe_b64decode(
            Data + Padding
        ).decode(
            "utf-8",
            errors="ignore"
        )

    except Exception:

        return ""


# ============================================================
# EXTRACT TEXT FROM EMAIL
# ============================================================

def ExtractTextFromPayload(
    Payload
):

    Text = ""

    Body = Payload.get(
        "body",
        {}
    )

    Data = Body.get(
        "data"
    )

    if Data:

        Text += DecodeBody(
            Data
        )

    Parts = Payload.get(
        "parts",
        []
    )

    for Part in Parts:

        Text += "\n"

        Text += ExtractTextFromPayload(
            Part
        )

    return Text


# ============================================================
# EXTRACT LINKS
# ============================================================

def ExtractLinks(Text):

    Pattern = (
        r"https?://[^\s<>\"']+"
    )

    Links = re.findall(
        Pattern,
        Text
    )

    CleanLinks = []

    for Link in Links:

        Link = Link.rstrip(
            ".,);]"
        )

        if Link not in CleanLinks:

            CleanLinks.append(
                Link
            )

    return CleanLinks


# ============================================================
# FIND SUBMISSION LINK
# ============================================================

def FindSubmissionLink(
    Text
):

    Links = ExtractLinks(
        Text
    )

    for Link in Links:

        LowerLink = Link.lower()

        if (
            "github.com" in LowerLink
            or
            "gitlab.com" in LowerLink
            or
            "bitbucket.org" in LowerLink
        ):

            return Link

    return None


# ============================================================
# GET THREAD
# ============================================================

def GetThreadMessages(
    Service,
    ThreadID
):

    Thread = (
        Service
        .users()
        .threads()
        .get(
            userId="me",
            id=ThreadID,
            format="full"
        )
        .execute()
    )

    return Thread.get(
        "messages",
        []
    )


# ============================================================
# CHECK WHETHER MESSAGE IS FROM USER
# ============================================================

def IsMyMessage(
    Message,
    MyEmail
):

    Sender = GetHeader(
        Message,
        "From"
    )

    return (
        MyEmail.lower()
        in Sender.lower()
    )


# ============================================================
# SAVE NEW SUBMISSION
# ============================================================

def UpdateSubmission(
    AssignmentID,
    SubmittedAt,
    SubmissionLink
):

    Connection = GetConnection()

    Cursor = Connection.cursor()

    Cursor.execute(
        """
        UPDATE assignments

        SET
            submitted_at = ?,
            submission_link = ?,
            status = ?,
            last_updated = datetime('now')

        WHERE id = ?
        """,

        (
            SubmittedAt,
            SubmissionLink,
            "SUBMITTED",
            AssignmentID
        )
    )

    Connection.commit()

    Connection.close()


# ============================================================
# SAVE LINK IF MISSING
# ============================================================

def SaveMissingLink(
    AssignmentID,
    SubmissionLink
):

    if not SubmissionLink:

        return False

    Connection = GetConnection()

    Cursor = Connection.cursor()

    Cursor.execute(
        """
        SELECT submission_link
        FROM assignments
        WHERE id = ?
        """,
        (
            AssignmentID,
        )
    )

    Result = Cursor.fetchone()

    ExistingLink = None

    if Result:

        ExistingLink = Result[0]

    if ExistingLink:

        Connection.close()

        return False

    Cursor.execute(
        """
        UPDATE assignments

        SET
            submission_link = ?,
            last_updated = datetime('now')

        WHERE id = ?
        """,

        (
            SubmissionLink,
            AssignmentID
        )
    )

    Connection.commit()

    Connection.close()

    return True


# ============================================================
# CHECK ONE ASSIGNMENT
# ============================================================

def CheckSubmission(
    Assignment
):

    (
        AssignmentID,
        Batch,
        AssignmentName,
        AccountName,
        ThreadID,
        Deadline,
        ExistingSubmittedAt,
        Status
    ) = Assignment


    # --------------------------------------------------------
    # ACCOUNT
    # --------------------------------------------------------

    Account = ACCOUNTS[
        AccountName
    ]

    MyEmail = Account[
        "email"
    ]


    # --------------------------------------------------------
    # GMAIL
    # --------------------------------------------------------

    Service = GetGmailService(
        AccountName
    )


    # --------------------------------------------------------
    # GET THREAD
    # --------------------------------------------------------

    Messages = GetThreadMessages(
        Service,
        ThreadID
    )


    # --------------------------------------------------------
    # FIND FIRST REPLY FROM USER
    # --------------------------------------------------------

    FirstSubmission = None

    FirstSubmissionLink = None


    for Message in Messages:

        # Ignore teacher's message

        if not IsMyMessage(
            Message,
            MyEmail
        ):

            continue


        # -----------------------------------------------
        # Submission timestamp
        # -----------------------------------------------

        SubmittedAt = GetHeader(
            Message,
            "Date"
        )


        # -----------------------------------------------
        # Read email body
        # -----------------------------------------------

        Payload = Message.get(
            "payload",
            {}
        )

        MessageText = (
            ExtractTextFromPayload(
                Payload
            )
        )


        # -----------------------------------------------
        # Find GitHub/GitLab/Bitbucket
        # -----------------------------------------------

        SubmissionLink = FindSubmissionLink(
            MessageText
        )


        # -----------------------------------------------
        # FIRST USER REPLY
        # -----------------------------------------------

        if FirstSubmission is None:

            FirstSubmission = SubmittedAt

            FirstSubmissionLink = (
                SubmissionLink
            )


    # ========================================================
    # NO REPLY FOUND
    # ========================================================

    if FirstSubmission is None:

        return False


    # ========================================================
    # ALREADY SUBMITTED
    # ========================================================

    if ExistingSubmittedAt:

        # Never overwrite the original
        # submission timestamp.

        # We can still save the GitHub
        # link if it is missing.

        LinkSaved = SaveMissingLink(
            AssignmentID,
            FirstSubmissionLink
        )

        return False


    # ========================================================
    # NEW SUBMISSION
    # ========================================================

    UpdateSubmission(

        AssignmentID=AssignmentID,

        SubmittedAt=FirstSubmission,

        SubmissionLink=FirstSubmissionLink

    )

    DisplayBatch = GetDisplayBatchName(
        Batch
    )


    print()

    print(
        f"NEW SUBMISSION FOUND: "
        f"{DisplayBatch} - "
        f"Assignment {AssignmentName}"
    )

    print(
        "Submitted:",
        FirstSubmission
    )


    if FirstSubmissionLink:

        print(
            "Submission:",
            FirstSubmissionLink
        )

    else:

        print(
            "Submission:",
            "No GitHub/GitLab/Bitbucket link found"
        )


    return True


# ============================================================
# MAIN
# ============================================================

def main():

    Assignments = GetAssignments()


    print()

    print("=" * 70)

    print(
        "              CHECKING SUBMISSIONS"
    )

    print("=" * 70)


    NewSubmissionCount = 0


    for Assignment in Assignments:

        Found = CheckSubmission(
            Assignment
        )

        if Found:

            NewSubmissionCount += 1


    print()

    print("=" * 70)

    print(
        "New submissions detected:",
        NewSubmissionCount
    )

    print("=" * 70)


# ============================================================
# PROGRAM ENTRY POINT
# ============================================================

if __name__ == "__main__":

    main()