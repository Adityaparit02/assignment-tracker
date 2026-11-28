import re
from datetime import datetime

from config import BATCHES, GetDisplayBatchName
from gmail_service import GetGmailService

from database import (
    CreateTables,
    AssignmentExists,
    AddAssignment
)

from deadline_popup import AskDeadlines


# ============================================================
# GET ALL BATCH EMAILS
# ============================================================

def GetBatchMessages(
    Service,
    Sender
):

    Query = f"from:{Sender}"

    AllMessages = []

    PageToken = None

    while True:

        Result = Service.users().messages().list(
            userId="me",
            q=Query,
            maxResults=100,
            pageToken=PageToken
        ).execute()

        Messages = Result.get(
            "messages",
            []
        )

        AllMessages.extend(
            Messages
        )

        PageToken = Result.get(
            "nextPageToken"
        )

        if not PageToken:

            break

    return AllMessages


# ============================================================
# GET MESSAGE DETAILS
# ============================================================

def GetMessageDetails(
    Service,
    MessageID
):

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

    Headers = Message.get(
        "payload",
        {}
    ).get(
        "headers",
        []
    )

    Data = {

        "id": MessageID,

        "thread_id": Message.get(
            "threadId",
            ""
        ),

        "from": "",

        "subject": "",

        "date": ""

    }

    for Header in Headers:

        Name = Header.get(
            "name",
            ""
        )

        Value = Header.get(
            "value",
            ""
        )

        if Name.lower() == "from":

            Data["from"] = Value

        elif Name.lower() == "subject":

            Data["subject"] = Value

        elif Name.lower() == "date":

            Data["date"] = Value

    return Data


# ============================================================
# CHECK WHETHER EMAIL IS AN ASSIGNMENT
# ============================================================

def IsAssignment(
    Subject,
    Keyword
):

    SubjectLower = Subject.lower()

    KeywordLower = Keyword.lower()

    # --------------------------------------------------------
    # PRIMARY CHECK
    #
    # This allows flexible assignment subjects such as:
    #
    # Java Programming Assignment - 20 & 21
    # Deep Learning Assignment - 57 & 58
    # Python - Machine Learning Assignment - 51
    # --------------------------------------------------------

    if KeywordLower in SubjectLower:

        return True

    # --------------------------------------------------------
    # GENERIC ASSIGNMENT CHECK
    #
    # If the configured keyword is not found but the subject
    # clearly contains the word "assignment", accept it.
    # --------------------------------------------------------

    if re.search(
        r"\bassignment\b",
        Subject,
        re.IGNORECASE
    ):

        return True

    return False


# ============================================================
# EXTRACT ASSIGNMENT NAME
# ============================================================

def ExtractAssignmentName(
    Subject
):

    # --------------------------------------------------------
    # STANDARD FORMAT
    #
    # Example:
    #
    # Assignment - 20 & 21
    # --------------------------------------------------------

    Match = re.search(
        r"Assignment\s*-\s*(.+)",
        Subject,
        re.IGNORECASE
    )

    if Match:

        return Match.group(
            1
        ).strip()

    # --------------------------------------------------------
    # FALLBACK
    #
    # Handles subjects where Assignment is followed by
    # additional text without a hyphen.
    # --------------------------------------------------------

    Match = re.search(
        r"Assignment\s+(.+)",
        Subject,
        re.IGNORECASE
    )

    if Match:

        return Match.group(
            1
        ).strip()

    # --------------------------------------------------------
    # FINAL FALLBACK
    # --------------------------------------------------------

    return Subject


# ============================================================
# CONVERT RECEIVED DATE
# ============================================================

def ConvertReceivedDate(
    DateString
):

    try:

        DateObject = datetime.strptime(
            DateString,
            "%a, %d %b %Y %H:%M:%S %z"
        )

        return DateObject.isoformat()

    except ValueError:

        return DateString


# ============================================================
# PROCESS ONE BATCH
# ============================================================

def ProcessBatch(
    Batch,
    Details
):

    print()

    print()

    print(
        f"Checking: {GetDisplayBatchName(Batch)}"
    )

    Account = Details[
        "account"
    ]

    Sender = Details[
        "sender"
    ]

    Keyword = Details[
        "subject_keyword"
    ]

    Service = GetGmailService(
        Account
    )

    Messages = GetBatchMessages(
        Service,
        Sender
    )

    NewAssignments = []

    for Message in Messages:

        MessageID = Message[
            "id"
        ]

        Email = GetMessageDetails(
            Service,
            MessageID
        )

        Subject = Email[
            "subject"
        ]

        # ----------------------------------------------------
        # IGNORE NON-ASSIGNMENT EMAILS
        # ----------------------------------------------------

        if not IsAssignment(
            Subject,
            Keyword
        ):

            continue

        # ----------------------------------------------------
        # CHECK DATABASE
        # ----------------------------------------------------

        ThreadID = Email[
            "thread_id"
        ]

        if AssignmentExists(
            ThreadID
        ):

            continue

        # ----------------------------------------------------
        # CREATE ASSIGNMENT DATA
        # ----------------------------------------------------

        AssignmentName = ExtractAssignmentName(
            Subject
        )

        ReceivedAt = ConvertReceivedDate(
            Email[
                "date"
            ]
        )

        NewAssignments.append({

            "batch": Batch,

            "account": Account,

            "sender": Email[
                "from"
            ],

            "subject": Subject,

            "assignment_name": AssignmentName,

            "thread_id": ThreadID,

            "message_id": MessageID,

            "received_at": ReceivedAt

        })

    return NewAssignments


# ============================================================
# SAVE ASSIGNMENTS
# ============================================================

def SaveAssignments(
    Assignments,
    Deadlines
):

    SavedCount = 0

    for Index, Assignment in enumerate(
        Assignments
    ):

        Deadline = Deadlines[
            Index
        ]

        AddAssignment(

            Batch=Assignment[
                "batch"
            ],

            Account=Assignment[
                "account"
            ],

            Sender=Assignment[
                "sender"
            ],

            Subject=Assignment[
                "subject"
            ],

            AssignmentName=Assignment[
                "assignment_name"
            ],

            ThreadID=Assignment[
                "thread_id"
            ],

            MessageID=Assignment[
                "message_id"
            ],

            ReceivedAt=Assignment[
                "received_at"
            ],

            Deadline=Deadline

        )

        SavedCount += 1

    return SavedCount


# ============================================================
# SCAN ALL BATCHES
# ============================================================

def ScanAllBatches():

    AllNewAssignments = []

    for Batch, Details in BATCHES.items():

        NewAssignments = ProcessBatch(
            Batch,
            Details
        )

        AllNewAssignments.extend(
            NewAssignments
        )

    return AllNewAssignments


# ============================================================
# HANDLE NEW ASSIGNMENTS
# ============================================================

def HandleNewAssignments(
    Assignments
):

    if not Assignments:

        return 0

    Deadlines = AskDeadlines(
        Assignments
    )

    # --------------------------------------------------------
    # USER CLOSED THE WINDOW
    # --------------------------------------------------------

    if not Deadlines:

        return 0

    return SaveAssignments(
        Assignments,
        Deadlines
    )


# ============================================================
# MAIN
# ============================================================

def main():

    CreateTables()

    NewAssignments = ScanAllBatches()

    SavedCount = HandleNewAssignments(
        NewAssignments
    )

    print()

    print(
        "=" * 70
    )

    print(
        "Assignments saved:",
        SavedCount
    )

    print(
        "=" * 70
    )


# ============================================================
# PROGRAM ENTRY POINT
# ============================================================

if __name__ == "__main__":

    main()

