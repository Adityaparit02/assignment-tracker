from datetime import datetime
from zoneinfo import ZoneInfo

from database import GetConnection


INDIA_TIMEZONE = ZoneInfo(
    "Asia/Kolkata"
)


def GetAssignments():

    Connection = GetConnection()

    Cursor = Connection.cursor()

    Cursor.execute("""
        SELECT
            id,
            batch,
            assignment_name,
            deadline,
            submitted_at,
            submission_link
        FROM assignments
        ORDER BY deadline
    """)

    Assignments = Cursor.fetchall()

    Connection.close()

    return Assignments


def ParseDeadline(
    Deadline
):

    DateObject = datetime.fromisoformat(
        Deadline
    )

    if DateObject.tzinfo is None:

        DateObject = DateObject.replace(
            tzinfo=INDIA_TIMEZONE
        )

    return DateObject


def ParseSubmissionDate(
    SubmittedAt
):

    return datetime.strptime(
        SubmittedAt,
        "%a, %d %b %Y %H:%M:%S %z"
    ).astimezone(
        INDIA_TIMEZONE
    )


def FormatDuration(
    Duration
):

    TotalSeconds = int(
        abs(Duration.total_seconds())
    )

    Days = TotalSeconds // 86400

    Remaining = TotalSeconds % 86400

    Hours = Remaining // 3600

    Remaining %= 3600

    Minutes = Remaining // 60

    Parts = []

    if Days:

        Parts.append(
            f"{Days} day"
            + ("s" if Days != 1 else "")
        )

    if Hours:

        Parts.append(
            f"{Hours} hour"
            + ("s" if Hours != 1 else "")
        )

    if Minutes:

        Parts.append(
            f"{Minutes} minute"
            + ("s" if Minutes != 1 else "")
        )

    if not Parts:

        return "less than 1 minute"

    return " ".join(
        Parts
    )


def main():

    Assignments = GetAssignments()

    CurrentTime = datetime.now(
        INDIA_TIMEZONE
    )

    Upcoming = []

    Submitted = []

    Overdue = []

    for Assignment in Assignments:

        (
            ID,
            Batch,
            AssignmentName,
            Deadline,
            SubmittedAt,
            SubmissionLink
        ) = Assignment

        DeadlineDate = ParseDeadline(
            Deadline
        )

        if SubmittedAt:

            SubmissionDate = ParseSubmissionDate(
                SubmittedAt
            )

            Difference = (
                DeadlineDate
                - SubmissionDate
            )

            Submitted.append(
                (
                    Batch,
                    AssignmentName,
                    DeadlineDate,
                    SubmissionDate,
                    Difference,
                    SubmissionLink
                )
            )

        elif DeadlineDate > CurrentTime:

            Remaining = (
                DeadlineDate
                - CurrentTime
            )

            Upcoming.append(
                (
                    Batch,
                    AssignmentName,
                    DeadlineDate,
                    Remaining
                )
            )

        else:

            Overdue.append(
                (
                    Batch,
                    AssignmentName,
                    DeadlineDate
                )
            )

    print()

    print("=" * 75)

    print(
        "                    ASSIGNMENT TRACKER"
    )

    print("=" * 75)

    # ==================================================
    # UPCOMING
    # ==================================================

    print()

    print(
        "                         UPCOMING"
    )

    print("-" * 75)

    if not Upcoming:

        print(
            "No pending assignments."
        )

    else:

        for (
            Batch,
            AssignmentName,
            DeadlineDate,
            Remaining
        ) in Upcoming:

            print()

            print(
                f"{Batch} | Assignment {AssignmentName}"
            )

            print(
                "Deadline  :",
                DeadlineDate.strftime(
                    "%d %b %Y"
                )
            )

            print(
                "Remaining :",
                FormatDuration(
                    Remaining
                )
            )

    # ==================================================
    # SUBMITTED
    # ==================================================

    print()

    print(
        "                         SUBMITTED"
    )

    print("-" * 75)

    if not Submitted:

        print(
            "No submissions."
        )

    else:

        for (
            Batch,
            AssignmentName,
            DeadlineDate,
            SubmissionDate,
            Difference,
            SubmissionLink
        ) in Submitted:

            print()

            print(
                f"{Batch} | Assignment {AssignmentName}"
            )

            print(
                "Submitted :",
                SubmissionDate.strftime(
                    "%d %b %Y, %I:%M:%S %p"
                )
            )

            if Difference.total_seconds() > 0:

                print(
                    "Timing    :",
                    FormatDuration(
                        Difference
                    ),
                    "early"
                )

            elif Difference.total_seconds() < 0:

                print(
                    "Timing    :",
                    FormatDuration(
                        Difference
                    ),
                    "late"
                )

            else:

                print(
                    "Timing    :",
                    "Exactly at deadline"
                )

            if SubmissionLink:

                print(
                    "Submission:",
                    SubmissionLink
                )

    # ==================================================
    # OVERDUE
    # ==================================================

    print()

    print(
        "                         OVERDUE"
    )

    print("-" * 75)

    if not Overdue:

        print(
            "No overdue assignments."
        )

    else:

        for (
            Batch,
            AssignmentName,
            DeadlineDate
        ) in Overdue:

            print()

            print(
                f"{Batch} | Assignment {AssignmentName}"
            )

            print(
                "Deadline :",
                DeadlineDate.strftime(
                    "%d %b %Y"
                )
            )

            print(
                "Status   : OVERDUE"
            )

    print()

    print("=" * 75)


if __name__ == "__main__":

    main()