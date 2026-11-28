from assignment_tracker import (
    ScanAllBatches,
    HandleNewAssignments
)

from database import CreateTables

from submission_tracker import (
    GetAssignments,
    CheckSubmission
)

from email_report import SendAssignmentReport

from cli import ShowDashboard

from rich.console import Console
from rich.panel import Panel
from rich.text import Text

from excel_report import GenerateExcelReport

Console = Console()


# ============================================================
# STARTUP BANNER
# ============================================================

def ShowStartupBanner():

    Console.print()

    Console.print(
        Panel(
            Text(
                "ASSIGNMENT TRACKER\n\n"
                "Gmail • Submissions • Deadlines • Reports",
                justify="center",
                style="bold cyan"
            ),
            border_style="cyan",
            padding=(1, 4)
        )
    )

    Console.print()


# ============================================================
# SCAN ASSIGNMENTS
# ============================================================

def ScanAssignments():

    Console.print()

    Console.print(
        Panel(
            Text(
                "SCANNING ASSIGNMENTS",
                style="bold cyan"
            ),
            border_style="cyan"
        )
    )

    # --------------------------------------------------------
    # SCAN ALL BATCHES
    # --------------------------------------------------------

    NewAssignments = ScanAllBatches()

    # --------------------------------------------------------
    # HANDLE NEW ASSIGNMENTS
    # --------------------------------------------------------

    if NewAssignments:

        Console.print()

        Console.print(
            f"[bold yellow]"
            f"{len(NewAssignments)} new assignment(s) detected"
            f"[/bold yellow]"
        )

        Console.print()

        SavedCount = HandleNewAssignments(
            NewAssignments
        )

        if SavedCount:

            Console.print()

            Console.print(
                f"[bold green]"
                f"✓ {SavedCount} assignment(s) saved"
                f"[/bold green]"
            )

        else:

            Console.print()

            Console.print(
                "[yellow]No assignments were saved[/yellow]"
            )

    else:

        Console.print()

        Console.print(
            "[bold green]✓ No new assignments[/bold green]"
        )

    return NewAssignments


# ============================================================
# SCAN SUBMISSIONS
# ============================================================

def ScanSubmissions():

    Console.print()

    Console.print(
        Panel(
            Text(
                "SCANNING SUBMISSIONS",
                style="bold cyan"
            ),
            border_style="cyan"
        )
    )

    Assignments = GetAssignments()

    NewSubmissions = 0

    for Assignment in Assignments:

        Found = CheckSubmission(
            Assignment
        )

        if Found:

            NewSubmissions += 1

    if NewSubmissions:

        Console.print(
            f"[bold green]"
            f"✓ {NewSubmissions} new submission(s) detected"
            f"[/bold green]"
        )

    else:

        Console.print(
            "[bold green]✓ No new submissions[/bold green]"
        )


# ============================================================
# SEND EMAIL REPORT
# ============================================================

def SendEmailReport():

    Console.print()

    Console.print(
        Panel(
            Text(
                "SENDING EMAIL REPORT",
                style="bold cyan"
            ),
            border_style="cyan"
        )
    )

    try:

        SendAssignmentReport()

        Console.print()

        Console.print(
            "[bold green]"
            "✓ HTML report sent successfully"
            "[/bold green]"
        )

        return True

    except Exception as Error:

        Console.print()

        Console.print(
            "[bold red]"
            "✗ Email sending failed"
            "[/bold red]"
        )

        Console.print(
            f"[red]{Error}[/red]"
        )

        return False


# ============================================================
# MAIN
# ============================================================

def main():

    # --------------------------------------------------------
    # STARTUP
    # --------------------------------------------------------

    ShowStartupBanner()

    # --------------------------------------------------------
    # DATABASE
    # --------------------------------------------------------

    CreateTables()

    # --------------------------------------------------------
    # ASSIGNMENTS
    # --------------------------------------------------------

    ScanAssignments()

    # --------------------------------------------------------
    # SUBMISSIONS
    # --------------------------------------------------------

    ScanSubmissions()

    # --------------------------------------------------------
    # EMAIL REPORT
    # --------------------------------------------------------

    EmailSuccess = SendEmailReport()

    # --------------------------------------------------------
    # FINAL DASHBOARD
    # --------------------------------------------------------

    Console.print()

    ShowDashboard()

    # --------------------------------------------------------
    # FINAL STATUS
    # --------------------------------------------------------

    Console.print()

    Console.print(
        "─" * 62
    )

    Console.print(
        "[bold green]"
        "✓ Database synchronized"
        "[/bold green]"
    )

    if EmailSuccess:

        Console.print(
            "[bold green]"
            "✓ Email report sent"
            "[/bold green]"
        )

    else:

        Console.print(
            "[bold red]"
            "✗ Email report failed"
            "[/bold red]"
        )

    Console.print(
        "─" * 62
    )

    Console.print()

    Console.print(
        Panel(
            Text(
                "TRACKER COMPLETE",
                justify="center",
                style="bold green"
            ),
            border_style="green",
            padding=(0, 4)
        )
    )

# ============================================================
# UPDATE EXCEL REPORT
# ============================================================

GenerateExcelReport()

# ============================================================
# PROGRAM ENTRY POINT
# ============================================================

if __name__ == "__main__":

    main()