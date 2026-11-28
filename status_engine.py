from datetime import datetime
from zoneinfo import ZoneInfo

from database import GetConnection


INDIA_TIMEZONE = ZoneInfo("Asia/Kolkata")


def GetAssignments():

    Connection = GetConnection()

    Cursor = Connection.cursor()

    Cursor.execute("""
        SELECT
            id,
            batch,
            assignment_name,
            deadline,
            submitted_at
        FROM assignments
        ORDER BY deadline
    """)

    Assignments = Cursor.fetchall()

    Connection.close()

    return Assignments


def ParseDate(DateString):

    DateObject = datetime.fromisoformat(
        DateString
    )

    # Our stored deadline doesn't contain
    # timezone information, so treat it as IST.

    if DateObject.tzinfo is None:

        DateObject = DateObject.replace(
            tzinfo=INDIA_TIMEZONE
        )

    return DateObject


def ParseSubmittedDate(DateString):

    try:

        DateObject = datetime.strptime(
            DateString,
            "%a, %d %b %Y %H:%M:%S %z"
        )

        return DateObject

    except ValueError:

        DateObject = datetime.fromisoformat(
            DateString
        )

        if DateObject.tzinfo is None:

            DateObject = DateObject.replace(
                tzinfo=INDIA_TIMEZONE
            )

        return DateObject


def FormatDuration(Duration):

    TotalSeconds = int(
        abs(Duration.total_seconds())
    )

    Days = TotalSeconds // 86400

    Remaining = TotalSeconds % 86400

    Hours = Remaining // 3600

    Remaining %= 3600

    Minutes = Remaining // 60

    Parts = []

    if Days > 0:

        Parts.append(
            f"{Days} day"
            + ("s" if Days != 1 else "")
        )

    if Hours > 0:

        Parts.append(
            f"{Hours} hour"
            + ("s" if Hours != 1 else "")
        )

    if Minutes > 0:

        Parts.append(
            f"{Minutes} minute"
            + ("s" if Minutes != 1 else "")
        )

    if not Parts:

        return "less than 1 minute"

    return " ".join(Parts)


def CalculateStatus(
    Deadline,
    SubmittedAt
):

    DeadlineDate = ParseDate(
        Deadline
    )

    # --------------------------------------------------
    # ASSIGNMENT SUBMITTED
    # --------------------------------------------------

    if SubmittedAt:

        SubmissionDate = ParseSubmittedDate(
            SubmittedAt
        )

        # Convert submission time to IST
        SubmissionDate = SubmissionDate.astimezone(
            INDIA_TIMEZONE
        )

        Difference = (
            DeadlineDate - SubmissionDate
        )

        if Difference.total_seconds() > 0:

            return (
                "SUBMITTED",
                FormatDuration(Difference)
                + " early"
            )

        elif Difference.total_seconds() < 0:

            return (
                "SUBMITTED",
                FormatDuration(Difference)
                + " late"
            )

        else:

            return (
                "SUBMITTED",
                "exactly at deadline"
            )

    # --------------------------------------------------
    # ASSIGNMENT NOT SUBMITTED
    # --------------------------------------------------

    CurrentTime = datetime.now(
        INDIA_TIMEZONE
    )

    Difference = (
        DeadlineDate - CurrentTime
    )

    if Difference.total_seconds() > 0:

        return (
            "PENDING",
            FormatDuration(Difference)
            + " remaining"
        )

    return (
        "OVERDUE",
        "Deadline passed"
    )


def main():

    Assignments = GetAssignments()

    print()

    print("=" * 75)

    print(
        "                    ASSIGNMENT STATUS"
    )

    print("=" * 75)

    for Assignment in Assignments:

        (
            ID,
            Batch,
            AssignmentName,
            Deadline,
            SubmittedAt
        ) = Assignment

        Status, Detail = CalculateStatus(
            Deadline,
            SubmittedAt
        )

        print()

        print("-" * 75)

        print(
            f"{Batch} | Assignment {AssignmentName}"
        )

        DeadlineDate = ParseDate(
            Deadline
        )

        print(
            "Deadline  :",
            DeadlineDate.strftime(
                "%d %b %Y"
            )
        )

        if Status == "SUBMITTED":

            SubmissionDate = ParseSubmittedDate(
                SubmittedAt
            )

            SubmissionDate = SubmissionDate.astimezone(
                INDIA_TIMEZONE
            )

            print(
                "Submitted :",
                SubmissionDate.strftime(
                    "%d %b %Y, %I:%M:%S %p"
                )
            )

            print(
                "Status    : SUBMITTED"
            )

            print(
                "Timing    :",
                Detail
            )

        elif Status == "PENDING":

            print(
                "Status    : PENDING"
            )

            print(
                "Remaining :",
                Detail
            )

        else:

            print(
                "Status    : OVERDUE"
            )

    print()

    print("=" * 75)


if __name__ == "__main__":

    main()