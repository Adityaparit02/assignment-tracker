from datetime import datetime
from zoneinfo import ZoneInfo
from html import escape
import re

from database import GetConnection
from email_sender import SendToAll


# ============================================================
# CONFIGURATION
# ============================================================

INDIA_TIMEZONE = ZoneInfo(
    "Asia/Kolkata"
)


# ============================================================
# GET ASSIGNMENTS FROM DATABASE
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
    """)

    Assignments = Cursor.fetchall()

    Connection.close()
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

    return DateObject.astimezone(
        INDIA_TIMEZONE
    )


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

    RemainingSeconds = (
        TotalSeconds % 86400
    )

    Hours = RemainingSeconds // 3600

    RemainingSeconds %= 3600

    Minutes = RemainingSeconds // 60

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


        if not SubmittedAt:

            continue


        HighestNumber = (
            GetHighestAssignmentNumber(
                AssignmentName
            )
        )


        if HighestNumber == 0:

            continue


        if Batch not in Progress:

            Progress[Batch] = 0


        if HighestNumber > Progress[Batch]:

            Progress[Batch] = HighestNumber


    return Progress


# ============================================================
# BUILD HTML REPORT
# ============================================================

def BuildHTMLReport():

    Assignments = GetAssignments()

    CurrentTime = datetime.now(
        INDIA_TIMEZONE
    )


    Upcoming = []

    Submitted = []

    Overdue = []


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
    # SORT DATA
    # ========================================================

    Upcoming.sort(
        key=lambda Item: Item[2]
    )


    Submitted.sort(
        key=lambda Item: Item[2],
        reverse=True
    )


    Overdue.sort(
        key=lambda Item: Item[2]
    )


    # ========================================================
    # ONLY LAST 5 SUBMISSIONS
    # ========================================================

    RecentlySubmitted = Submitted[:5]


    # ========================================================
    # COUNTS
    # ========================================================

    UpcomingCount = len(
        Upcoming
    )


    OverdueCount = len(
        Overdue
    )


    # ========================================================
    # BATCH PROGRESS
    # ========================================================

    Progress = GetBatchProgress(
        Assignments
    )

    CProgress = Progress.get(
        "Pre Placement Activity (PPA)",
        0
    )


    PythonProgress = Progress.get(
        "Python Machine Learning",
        0
    )


    # ========================================================
    # DATE
    # ========================================================

    Today = CurrentTime.strftime(
        "%d %B %Y"
    )


    # ========================================================
    # START HTML
    # ========================================================

    HTML = f"""
<!DOCTYPE html>

<html>

<head>

<meta charset="UTF-8">

<meta name="viewport"
      content="width=device-width,
               initial-scale=1.0">

<title>Assignment Tracker</title>

</head>


<body style="
margin:0;
padding:0;
background:#f3f4f6;
font-family:-apple-system,
             BlinkMacSystemFont,
             'Segoe UI',
             Arial,
             sans-serif;
">


<table width="100%"
       cellpadding="0"
       cellspacing="0"
       style="
       background:#f3f4f6;
       padding:30px 10px;
       ">

<tr>

<td align="center">


<table width="650"
       cellpadding="0"
       cellspacing="0"
       style="
       max-width:650px;
       width:100%;
       background:#ffffff;
       border-radius:14px;
       overflow:hidden;
       ">


<!-- =====================================================
     HEADER
====================================================== -->

<tr>

<td style="
background:#111827;
padding:30px 25px;
text-align:center;
">

<div style="
font-size:28px;
font-weight:700;
color:#ffffff;
">

Assignment Tracker

</div>


<div style="
margin-top:7px;
font-size:14px;
color:#9ca3af;
">

{Today}

</div>

</td>

</tr>


<!-- =====================================================
     OVERVIEW
====================================================== -->

<tr>

<td style="
padding:25px 20px 10px 20px;
">


<table width="100%"
       cellpadding="0"
       cellspacing="0">

<tr>


<!-- ===================================================
     UPCOMING
==================================================== -->

<td width="32%"
    align="center"
    style="
    padding:16px 5px;
    background:#eff6ff;
    border-radius:10px;
    ">

<div style="
font-size:28px;
font-weight:700;
color:#2563eb;
">

{UpcomingCount}

</div>


<div style="
font-size:11px;
color:#6b7280;
margin-top:5px;
font-weight:700;
">

UPCOMING

</div>

</td>


<td width="2%">
</td>


<!-- ===================================================
     C PROGRAMMING
==================================================== -->

<td width="32%"
    align="center"
    style="
    padding:16px 5px;
    background:#f0fdf4;
    border-radius:10px;
    ">

<div style="
font-size:28px;
font-weight:700;
color:#16a34a;
">

{CProgress}

</div>


<div style="
font-size:11px;
color:#6b7280;
margin-top:5px;
font-weight:700;
">

PRE PLACEMENT ACTIVITY (PPA)
</div>


<div style="
font-size:10px;
color:#9ca3af;
margin-top:3px;
">

SUBMITTED

</div>

</td>


<td width="2%">
</td>


<!-- ===================================================
     PYTHON MACHINE LEARNING
==================================================== -->

<td width="32%"
    align="center"
    style="
    padding:16px 5px;
    background:#f0fdf4;
    border-radius:10px;
    ">

<div style="
font-size:28px;
font-weight:700;
color:#16a34a;
">

{PythonProgress}

</div>


<div style="
font-size:11px;
color:#6b7280;
margin-top:5px;
font-weight:700;
">

PYTHON ML

</div>


<div style="
font-size:10px;
color:#9ca3af;
margin-top:3px;
">

SUBMITTED

</div>

</td>


</tr>

</table>

</td>

</tr>


<!-- =====================================================
     CONTENT
====================================================== -->

<tr>

<td style="
padding:10px 25px 30px 25px;
">


<!-- =====================================================
     UPCOMING ASSIGNMENTS
====================================================== -->

<div style="
font-size:21px;
font-weight:700;
color:#111827;
margin-bottom:16px;
">

Upcoming Assignments

</div>

"""


    # ========================================================
    # NO UPCOMING
    # ========================================================

    if not Upcoming:

        HTML += """

<div style="
padding:16px;
background:#f0fdf4;
border-radius:10px;
color:#166534;
font-weight:600;
">

✓ No pending assignments

</div>

"""


    # ========================================================
    # UPCOMING CARDS
    # ========================================================

    else:

        for (
            Batch,
            AssignmentName,
            DeadlineDate,
            Remaining
        ) in Upcoming:


            # ------------------------------------------------
            # URGENCY
            # ------------------------------------------------

            if Remaining.total_seconds() <= 86400:

                BorderColor = "#f59e0b"

                BackgroundColor = "#fffbeb"

                TextColor = "#b45309"

                UrgencyText = (
                    FormatDuration(
                        Remaining
                    )
                    + " remaining"
                )


            else:

                BorderColor = "#2563eb"

                BackgroundColor = "#eff6ff"

                TextColor = "#2563eb"

                UrgencyText = (
                    FormatDuration(
                        Remaining
                    )
                    + " remaining"
                )


            HTML += f"""

<table width="100%"
       cellpadding="0"
       cellspacing="0"
       style="
       margin-bottom:14px;
       background:{BackgroundColor};
       border-left:5px solid {BorderColor};
       border-radius:9px;
       ">

<tr>

<td style="
padding:17px;
">


<div style="
font-size:13px;
color:#6b7280;
margin-bottom:5px;
">

{escape(Batch)}

</div>


<div style="
font-size:17px;
font-weight:700;
color:#111827;
">

Assignment {escape(AssignmentName)}

</div>


<div style="
margin-top:9px;
font-size:14px;
color:#374151;
">

Due:
<strong>
{DeadlineDate.strftime("%d %b %Y")}
</strong>

</div>


<div style="
margin-top:5px;
font-size:13px;
color:{TextColor};
font-weight:700;
">

{UrgencyText}

</div>


</td>

</tr>

</table>

"""


    # ========================================================
    # DIVIDER
    # ========================================================

    HTML += """

<div style="
height:1px;
background:#e5e7eb;
margin:30px 0;
"></div>


<!-- =====================================================
     RECENTLY SUBMITTED
====================================================== -->

<div style="
font-size:21px;
font-weight:700;
color:#111827;
margin-bottom:5px;
">

Recently Submitted

</div>


<div style="
font-size:13px;
color:#9ca3af;
margin-bottom:16px;
">

Last 5 submissions

</div>

"""


    # ========================================================
    # NO SUBMISSIONS
    # ========================================================

    if not RecentlySubmitted:

        HTML += """

<div style="
padding:16px;
background:#f9fafb;
border-radius:10px;
color:#6b7280;
">

No submissions yet.

</div>

"""


    # ========================================================
    # RECENT SUBMISSIONS
    # ========================================================

    else:

        for (
            Batch,
            AssignmentName,
            SubmissionDate,
            Difference,
            SubmissionLink
        ) in RecentlySubmitted:


            # ------------------------------------------------
            # TIMING
            # ------------------------------------------------

            if Difference.total_seconds() > 0:

                TimingText = (
                    FormatDuration(
                        Difference
                    )
                    + " early"
                )

                TimingColor = "#15803d"


            elif Difference.total_seconds() < 0:

                TimingText = (
                    FormatDuration(
                        Difference
                    )
                    + " late"
                )

                TimingColor = "#dc2626"


            else:

                TimingText = (
                    "Exactly at deadline"
                )

                TimingColor = "#ca8a04"


            # ------------------------------------------------
            # SUBMISSION BUTTON
            # ------------------------------------------------

            SubmissionButton = ""


            if SubmissionLink:

                SubmissionButton = f"""

<a href="{escape(SubmissionLink)}"
   style="
   display:inline-block;
   margin-top:13px;
   padding:9px 15px;
   background:#111827;
   color:#ffffff;
   text-decoration:none;
   border-radius:7px;
   font-size:13px;
   font-weight:600;
   ">

View Submission →

</a>

"""


            # ------------------------------------------------
            # SUBMISSION CARD
            # ------------------------------------------------

            HTML += f"""

<table width="100%"
       cellpadding="0"
       cellspacing="0"
       style="
       margin-bottom:14px;
       background:#f0fdf4;
       border-left:5px solid #16a34a;
       border-radius:9px;
       ">

<tr>

<td style="
padding:17px;
">


<div style="
font-size:13px;
color:#6b7280;
margin-bottom:5px;
">

{escape(Batch)}

</div>


<div style="
font-size:17px;
font-weight:700;
color:#111827;
">

✓ Assignment {escape(AssignmentName)}

</div>


<div style="
margin-top:9px;
font-size:13px;
color:#374151;
">

Submitted:
<strong>
{SubmissionDate.strftime("%d %b %Y, %I:%M %p")}
</strong>

</div>


<div style="
margin-top:5px;
font-size:13px;
color:{TimingColor};
font-weight:600;
">

{TimingText}

</div>


{SubmissionButton}


</td>

</tr>

</table>

"""


    # ========================================================
    # DIVIDER
    # ========================================================

    HTML += """

<div style="
height:1px;
background:#e5e7eb;
margin:30px 0;
"></div>


<!-- =====================================================
     OVERDUE
====================================================== -->

<div style="
font-size:21px;
font-weight:700;
color:#111827;
margin-bottom:16px;
">

Overdue

</div>

"""


    # ========================================================
    # NO OVERDUE
    # ========================================================

    if not Overdue:

        HTML += """

<div style="
padding:16px;
background:#f0fdf4;
border-radius:10px;
color:#166534;
font-weight:600;
">

✓ No overdue assignments

</div>

"""


    # ========================================================
    # OVERDUE CARDS
    # ========================================================

    else:

        for (
            Batch,
            AssignmentName,
            DeadlineDate
        ) in Overdue:

            HTML += f"""

<table width="100%"
       cellpadding="0"
       cellspacing="0"
       style="
       margin-bottom:14px;
       background:#fef2f2;
       border-left:5px solid #dc2626;
       border-radius:9px;
       ">

<tr>

<td style="
padding:17px;
">


<div style="
font-size:13px;
color:#6b7280;
margin-bottom:5px;
">

{escape(Batch)}

</div>


<div style="
font-size:17px;
font-weight:700;
color:#111827;
">

Assignment {escape(AssignmentName)}

</div>


<div style="
margin-top:8px;
font-size:13px;
color:#dc2626;
font-weight:700;
">

OVERDUE

</div>


<div style="
margin-top:4px;
font-size:13px;
color:#6b7280;
">

Deadline:
{DeadlineDate.strftime("%d %b %Y")}

</div>


</td>

</tr>

</table>

"""


    # ========================================================
    # PROJECT CREDITS + FOOTER
    # ========================================================

    HTML += """

</td>

</tr>


<!-- =====================================================
     PROJECT CREDITS
====================================================== -->

<tr>

<td style="
    padding:0 25px 30px 25px;
">

<table width="100%"
       cellpadding="0"
       cellspacing="0"
       style="
       background:#f9fafb;
       border:2px solid #06b6d4;
       border-radius:12px;
       ">

<tr>

<td style="
    padding:24px 18px;
    text-align:center;
">

<div style="
    font-size:16px;
    font-weight:700;
    color:#0891b2;
    letter-spacing:0.5px;
    margin-bottom:16px;
">


</div>


<div style="
    font-size:12px;
    color:#6b7280;
    line-height:1.6;
">

This project was inspired and developed under the<br>
valuable mentorship of

</div>


<div style="
    margin-top:10px;
    font-size:16px;
    font-weight:700;
    color:#111827;
">

Mr. Piyush Manohar Khairnar

</div>


<div style="
    margin-top:4px;
    font-size:13px;
    font-weight:600;
    color:#0891b2;
">

Marvellous Infosystems

</div>


<div style="
    height:1px;
    background:#e5e7eb;
    margin:18px 35px;
">

</div>


<div style="
    font-size:12px;
    color:#6b7280;
">

Designed &amp; Developed by

</div>


<div style="
    margin-top:6px;
    font-size:14px;
    font-weight:600;
    color:#4b5563;
">

Aditya Namdeo Parit

</div>


<div style="
    margin-top:12px;
    font-size:11px;
    font-style:italic;
    color:#9ca3af;
">

Powered by Python Automation

</div>

</td>

</tr>

</table>

</td>

</tr>


<!-- =====================================================
     FOOTER
====================================================== -->

<tr>

<td style="
    padding:20px 25px;
    background:#f9fafb;
    text-align:center;
    border-top:1px solid #e5e7eb;
">


<div style="
    font-size:12px;
    color:#9ca3af;
">

Automatically generated by
<strong>Assignment Tracker</strong>

</div>


<div style="
    margin-top:6px;
    font-size:11px;
    color:#d1d5db;
">

Gmail • Submissions • Deadlines • Reports

</div>


</td>

</tr>


</table>


</body>

</html>
"""


    return HTML


# ============================================================
# SEND REPORT
# ============================================================

def SendAssignmentReport():

    HTMLReport = BuildHTMLReport()


    Today = datetime.now(
        INDIA_TIMEZONE
    ).strftime(
        "%d %b %Y"
    )


    Subject = (
        "Assignment Tracker - "
        + Today
    )


    SentCount, FailedRecipients = SendToAll(
        Subject,
        HTMLReport
    )


    return (
        SentCount,
        FailedRecipients
    )


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":

    SentCount, FailedRecipients = (
        SendAssignmentReport()
    )

    print(
        "Emails sent:",
        SentCount
    )