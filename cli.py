from datetime import datetime
from zoneinfo import ZoneInfo
import re

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from rich import box

from database import GetConnection


# ============================================================
# RICH CONSOLE
# ============================================================

console = Console()


# ============================================================
# TIMEZONE
# ============================================================

INDIA_TIMEZONE = ZoneInfo(
    "Asia/Kolkata"
)


# ============================================================
# GET DATA
# ============================================================

def GetAssignments():

    Connection = GetConnection()

    Cursor = Connection.cursor()

    Cursor.execute("""
        SELECT
            batch,
            assignment_name,
            deadline,
            submitted_at,
            submission_link
        FROM assignments
        ORDER BY deadline
    """)

    Assignments = Cursor.fetchall()
    Assignments = [
    (
        "Pre Placement Activity (PPA)"
        if Assignment[0] == "C Programming"
        else (
            "Python Machine Learning"
            if Assignment[0] == "Python Machine Learning"
            else Assignment[0]
        ),
        *Assignment[1:]
    )
    for Assignment in Assignments
]
    Connection.close()

    return Assignments


# ============================================================
# PARSE DEADLINE
# ============================================================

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


# ============================================================
# PARSE SUBMISSION DATE
# ============================================================

def ParseSubmissionDate(
    SubmittedAt
):

    return datetime.strptime(
        SubmittedAt,
        "%a, %d %b %Y %H:%M:%S %z"
    ).astimezone(
        INDIA_TIMEZONE
    )


# ============================================================
# FORMAT DURATION
# ============================================================

def FormatDuration(
    Duration
):

    TotalSeconds = int(
        abs(
            Duration.total_seconds()
        )
    )

    Days = TotalSeconds // 86400

    Remaining = TotalSeconds % 86400

    Hours = Remaining // 3600

    Remaining %= 3600

    Minutes = Remaining // 60

    Parts = []

    if Days:

        Parts.append(
            f"{Days}d"
        )

    if Hours:

        Parts.append(
            f"{Hours}h"
        )

    if Minutes:

        Parts.append(
            f"{Minutes}m"
        )

    if not Parts:

        return "<1m"

    return " ".join(
        Parts
    )


# ============================================================
# EXTRACT HIGHEST ASSIGNMENT NUMBER
# ============================================================

def GetHighestAssignmentNumber(
    AssignmentName
):

    Numbers = re.findall(
        r"\d+",
        AssignmentName
    )

    if not Numbers:

        return 0

    return max(
        int(Number)
        for Number in Numbers
    )


# ============================================================
# GET BATCH PROGRESS
# ============================================================

def GetBatchProgress(
    Assignments
):

    Progress = {}

    for Assignment in Assignments:

        (
            Batch,
            AssignmentName,
            Deadline,
            SubmittedAt,
            SubmissionLink
        ) = Assignment

        # ----------------------------------------------------
        # ONLY SUBMITTED ASSIGNMENTS COUNT
        # ----------------------------------------------------

        if not SubmittedAt:

            continue

        HighestNumber = (
            GetHighestAssignmentNumber(
                AssignmentName
            )
        )

        # ----------------------------------------------------
        # FIRST ASSIGNMENT FOUND
        # ----------------------------------------------------

        if Batch not in Progress:

            Progress[Batch] = 0

        # ----------------------------------------------------
        # KEEP HIGHEST NUMBER
        # ----------------------------------------------------

        if HighestNumber > Progress[Batch]:

            Progress[Batch] = HighestNumber

    return Progress


# ============================================================
# BUILD STATUS DATA
# ============================================================

def GetStatusData():

    Assignments = GetAssignments()

    CurrentTime = datetime.now(
        INDIA_TIMEZONE
    )

    Upcoming = []

    Submitted = []

    Overdue = []

    # --------------------------------------------------------
    # BATCH PROGRESS
    # --------------------------------------------------------

    BatchProgress = GetBatchProgress(
        Assignments
    )

    # ========================================================
    # CLASSIFY ASSIGNMENTS
    # ========================================================

    for Assignment in Assignments:

        (
            Batch,
            AssignmentName,
            Deadline,
            SubmittedAt,
            SubmissionLink
        ) = Assignment

        DeadlineDate = ParseDeadline(
            Deadline
        )

        # ----------------------------------------------------
        # SUBMITTED
        # ----------------------------------------------------

        if SubmittedAt:

            SubmissionDate = (
                ParseSubmissionDate(
                    SubmittedAt
                )
            )

            Difference = (
                DeadlineDate
                - SubmissionDate
            )

            Submitted.append(
                (
                    Batch,
                    AssignmentName,
                    SubmissionDate,
                    Difference,
                    SubmissionLink
                )
            )

            continue

        # ----------------------------------------------------
        # UPCOMING
        # ----------------------------------------------------

        if DeadlineDate > CurrentTime:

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

            continue

        # ----------------------------------------------------
        # OVERDUE
        # ----------------------------------------------------

        Overdue.append(
            (
                Batch,
                AssignmentName,
                DeadlineDate
            )
        )

    # ========================================================
    # SORT UPCOMING
    # ========================================================

    Upcoming.sort(
        key=lambda Item: Item[2]
    )

    # ========================================================
    # SORT SUBMISSIONS
    # ========================================================

    Submitted.sort(
        key=lambda Item: Item[2],
        reverse=True
    )

    # ========================================================
    # SORT OVERDUE
    # ========================================================

    Overdue.sort(
        key=lambda Item: Item[2]
    )

    return (
        Upcoming,
        Submitted,
        Overdue,
        BatchProgress
    )


# ============================================================
# HEADER
# ============================================================

def ShowHeader():

    CurrentTime = datetime.now(
        INDIA_TIMEZONE
    )

    DateText = CurrentTime.strftime(
        "%A, %d %B %Y"
    )

    TimeText = CurrentTime.strftime(
        "%I:%M %p"
    )

    Header = Text()

    Header.append(
        "ASSIGNMENT TRACKER\n",
        style="bold white"
    )

    Header.append(
        f"{DateText}  •  {TimeText}",
        style="dim"
    )

    console.print()

    console.print(
        Panel(
            Header,
            border_style="cyan",
            box=box.ROUNDED,
            padding=(1, 3)
        )
    )


# ============================================================
# SUMMARY
# ============================================================

def ShowSummary(
    Upcoming,
    Submitted,
    Overdue,
    BatchProgress
):

    Summary = Table(
        show_header=False,
        box=None,
        expand=True
    )

    # --------------------------------------------------------
    # THREE COLUMNS
    # --------------------------------------------------------

    Summary.add_column(
        justify="center"
    )

    Summary.add_column(
        justify="center"
    )

    Summary.add_column(
        justify="center"
    )

    # --------------------------------------------------------
    # VALUES
    # --------------------------------------------------------

    CProgress = BatchProgress.get(
        "Pre Placement Activity (PPA)",
        0
    )

    PythonProgress = BatchProgress.get(
        "Python Machine Learning",
        0
    )

    # --------------------------------------------------------
    # NUMBERS
    # --------------------------------------------------------

    Summary.add_row(

        Text(
            str(len(Upcoming)),
            style="bold cyan"
        ),

        Text(
            str(CProgress),
            style="bold green"
        ),

        Text(
            str(PythonProgress),
            style="bold green"
        )
    )

    # --------------------------------------------------------
    # LABELS
    # --------------------------------------------------------

    Summary.add_row(

        "UPCOMING",

        "PRE PLACEMENT ACTIVITY (PPA)\nSUBMITTED",
        "PYTHON ML\nSUBMITTED"

    )

    # --------------------------------------------------------
    # DISPLAY
    # --------------------------------------------------------

    console.print()

    console.print(
        Panel(
            Summary,
            title="Overview",
            border_style="blue",
            box=box.ROUNDED
        )
    )


# ============================================================
# UPCOMING TABLE
# ============================================================

def ShowUpcoming(
    Upcoming
):

    console.print()

    TableObject = Table(
        title="Upcoming Assignments",
        box=box.ROUNDED,
        border_style="blue",
        expand=True
    )

    TableObject.add_column(
        "Batch",
        style="white",
        no_wrap=True
    )

    TableObject.add_column(
        "Assignment",
        style="bold"
    )

    TableObject.add_column(
        "Deadline",
        justify="center"
    )

    TableObject.add_column(
        "Remaining",
        justify="right"
    )

    if not Upcoming:

        TableObject.add_row(
            "—",
            "No pending assignments",
            "—",
            "—"
        )

    else:

        for (
            Batch,
            AssignmentName,
            DeadlineDate,
            Remaining
        ) in Upcoming:

            RemainingText = (
                FormatDuration(
                    Remaining
                )
            )

            # ------------------------------------------------
            # LESS THAN ONE DAY
            # ------------------------------------------------

            if Remaining.total_seconds() < 86400:

                RemainingStyle = (
                    "bold yellow"
                )

            else:

                RemainingStyle = (
                    "cyan"
                )

            TableObject.add_row(

                Batch,

                f"Assignment {AssignmentName}",

                DeadlineDate.strftime(
                    "%d %b %Y"
                ),

                Text(
                    RemainingText,
                    style=RemainingStyle
                )
            )

    console.print(
        TableObject
    )


# ============================================================
# RECENT SUBMISSIONS
# ============================================================

def ShowRecentSubmissions(
    Submitted
):

    console.print()

    TableObject = Table(
        title="Recently Submitted • Last 5",
        box=box.ROUNDED,
        border_style="green",
        expand=True
    )

    TableObject.add_column(
        "Batch",
        no_wrap=True
    )

    TableObject.add_column(
        "Assignment",
        style="bold"
    )

    TableObject.add_column(
        "Submitted",
        justify="center"
    )

    TableObject.add_column(
        "Timing",
        justify="right"
    )

    Recent = Submitted[:5]

    if not Recent:

        TableObject.add_row(
            "—",
            "No submissions yet",
            "—",
            "—"
        )

    else:

        for (
            Batch,
            AssignmentName,
            SubmissionDate,
            Difference,
            SubmissionLink
        ) in Recent:

            if Difference.total_seconds() > 0:

                Timing = (
                    FormatDuration(
                        Difference
                    )
                    + " early"
                )

                TimingStyle = (
                    "green"
                )

            elif Difference.total_seconds() < 0:

                Timing = (
                    FormatDuration(
                        Difference
                    )
                    + " late"
                )

                TimingStyle = (
                    "red"
                )

            else:

                Timing = (
                    "On deadline"
                )

                TimingStyle = (
                    "yellow"
                )

            TableObject.add_row(

                Batch,

                "✓ "
                + f"Assignment {AssignmentName}",

                SubmissionDate.strftime(
                    "%d %b %Y, %I:%M %p"
                ),

                Text(
                    Timing,
                    style=TimingStyle
                )

            )

    console.print(
        TableObject
    )


# ============================================================
# OVERDUE
# ============================================================

def ShowOverdue(
    Overdue
):

    console.print()

    TableObject = Table(
        title="Overdue",
        box=box.ROUNDED,
        border_style="red",
        expand=True
    )

    TableObject.add_column(
        "Batch"
    )

    TableObject.add_column(
        "Assignment",
        style="bold"
    )

    TableObject.add_column(
        "Deadline",
        justify="center"
    )

    if not Overdue:

        TableObject.add_row(

            "✓",

            Text(
                "No overdue assignments",
                style="bold green"
            ),

            "—"

        )

    else:

        for (
            Batch,
            AssignmentName,
            DeadlineDate
        ) in Overdue:

            TableObject.add_row(

                Batch,

                Text(
                    f"Assignment {AssignmentName}",
                    style="bold red"
                ),

                DeadlineDate.strftime(
                    "%d %b %Y"
                )

            )

    console.print(
        TableObject
    )


# ============================================================
# FOOTER
# ============================================================

def ShowFooter():

    console.print()

    Footer = Text()

    Footer.append(
        "✓ Database synchronized    ",
        style="green"
    )

    Footer.append(
        "•    ",
        style="dim"
    )

    Footer.append(
        "Assignment Tracker ready",
        style="cyan"
    )

    console.print(
        Panel(
            Footer,
            border_style="dim",
            box=box.ROUNDED
        )
    )


# ============================================================
# PROJECT ACKNOWLEDGEMENT
# ============================================================

def ShowAcknowledgement():

    console.print()

    Acknowledgement = Text()

    Acknowledgement.append(
        "ACKNOWLEDGEMENT\n\n",
        style="bold cyan"
    )

    Acknowledgement.append(
        "This project was inspired and developed under the\n"
        "valuable mentorship of\n\n",
        style="white"
    )

    Acknowledgement.append(
        "Mr. Piyush Manohar Khairnar\n",
        style="bold white"
    )

    Acknowledgement.append(
        "Marvellous Infosystems\n\n",
        style="cyan"
    )

    Acknowledgement.append(
        "Designed & Developed by\n\n",
        style="white"
    )

    Acknowledgement.append(
        "Aditya Namdeo Parit\n\n",
        style="dim"
    )

    Acknowledgement.append(
        "Powered by Python Automation",
        style="dim italic"
    )

    console.print(
        Panel(
            Acknowledgement,
        
            title_align="center",
            border_style="cyan",
            box=box.DOUBLE,
            padding=(1, 6),
            expand=True
        )
    )

# ============================================================
# MAIN CLI DISPLAY
# ============================================================

def ShowDashboard():

    (
        Upcoming,
        Submitted,
        Overdue,
        BatchProgress
    ) = GetStatusData()

    ShowHeader()

    ShowSummary(
        Upcoming,
        Submitted,
        Overdue,
        BatchProgress
    )

    ShowUpcoming(
        Upcoming
    )

    ShowRecentSubmissions(
        Submitted
    )

    ShowOverdue(
        Overdue
    )

    ShowFooter()


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":

    ShowDashboard()