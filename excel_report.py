import os
from datetime import datetime
from zoneinfo import ZoneInfo

from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo

from database import GetConnection
from config import GetDisplayBatchName


# ============================================================
# CONFIGURATION
# ============================================================

INDIA_TIMEZONE = ZoneInfo(
    "Asia/Kolkata"
)

EXCEL_FILE = "data/AssignmentTracker.xlsx"


# ============================================================
# GET ASSIGNMENTS
# ============================================================

def GetAssignments():

    Connection = GetConnection()

    Cursor = Connection.cursor()

    Cursor.execute("""
        SELECT
            id,
            batch,
            assignment_name,
            received_at,
            deadline,
            submitted_at,
            submission_link,
            status,
            last_updated
        FROM assignments
        ORDER BY deadline
    """)

    Assignments = Cursor.fetchall()

    Connection.close()

    return Assignments


# ============================================================
# PARSE DEADLINE
# ============================================================

def ParseDeadline(
    Deadline
):

    if not Deadline:
        return None

    try:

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

    except ValueError:

        return None


# ============================================================
# PARSE SUBMISSION DATE
# ============================================================

def ParseSubmissionDate(
    SubmittedAt
):

    if not SubmittedAt:
        return None

    try:

        return datetime.strptime(
            SubmittedAt,
            "%a, %d %b %Y %H:%M:%S %z"
        ).astimezone(
            INDIA_TIMEZONE
        )

    except ValueError:

        return None


# ============================================================
# FORMAT DATE
# ============================================================

def FormatDate(
    DateObject
):

    if not DateObject:
        return ""

    return DateObject.strftime(
        "%d %b %Y"
    )


# ============================================================
# FORMAT DATE AND TIME
# ============================================================

def FormatDateTime(
    DateObject
):

    if not DateObject:
        return ""

    return DateObject.strftime(
        "%d %b %Y, %I:%M %p"
    )


# ============================================================
# CALCULATE CURRENT STATUS
# ============================================================

def GetCurrentStatus(
    Deadline,
    SubmittedAt
):

    if SubmittedAt:

        return "SUBMITTED"

    DeadlineDate = ParseDeadline(
        Deadline
    )

    if not DeadlineDate:

        return "PENDING"

    CurrentTime = datetime.now(
        INDIA_TIMEZONE
    )

    if DeadlineDate > CurrentTime:

        return "UPCOMING"

    return "OVERDUE"


# ============================================================
# BATCH NAME
# ============================================================

def GetBatchName(
    Batch
):

    return GetDisplayBatchName(
        Batch
    )


# ============================================================
# STYLE WORKSHEET
# ============================================================

def StyleWorksheet(
    Worksheet
):

    Worksheet.freeze_panes = "A2"

    Worksheet.auto_filter.ref = (
        Worksheet.dimensions
    )

    HeaderFill = PatternFill(
        "solid",
        fgColor="1F2937"
    )

    HeaderFont = Font(
        color="FFFFFF",
        bold=True
    )

    ThinBorder = Border(
        bottom=Side(
            style="thin",
            color="D1D5DB"
        )
    )

    for Cell in Worksheet[1]:

        Cell.fill = HeaderFill
        Cell.font = HeaderFont
        Cell.alignment = Alignment(
            horizontal="center",
            vertical="center"
        )
        Cell.border = ThinBorder

    Worksheet.row_dimensions[1].height = 24

    for Row in Worksheet.iter_rows(
        min_row=2
    ):

        for Cell in Row:

            Cell.alignment = Alignment(
                vertical="center"
            )


# ============================================================
# AUTO COLUMN WIDTH
# ============================================================

def AutoFitColumns(
    Worksheet
):

    for ColumnCells in Worksheet.columns:

        MaximumLength = 0

        ColumnLetter = get_column_letter(
            ColumnCells[0].column
        )

        for Cell in ColumnCells:

            if Cell.value is not None:

                CellLength = len(
                    str(Cell.value)
                )

                if CellLength > MaximumLength:

                    MaximumLength = CellLength

        Worksheet.column_dimensions[
            ColumnLetter
        ].width = min(
            MaximumLength + 3,
            55
        )


# ============================================================
# ADD TABLE
# ============================================================

def AddTable(
    Worksheet,
    Name
):

    if Worksheet.max_row < 2:
        return

    Reference = (
        f"A1:"
        f"{get_column_letter(Worksheet.max_column)}"
        f"{Worksheet.max_row}"
    )

    TableObject = Table(
        displayName=Name,
        ref=Reference
    )

    Style = TableStyleInfo(
        name="TableStyleMedium2",
        showFirstColumn=False,
        showLastColumn=False,
        showRowStripes=True,
        showColumnStripes=False
    )

    TableObject.tableStyleInfo = Style

    Worksheet.add_table(
        TableObject
    )


# ============================================================
# CREATE DASHBOARD
# ============================================================

def CreateDashboard(
    WorkbookObject,
    Assignments
):

    Worksheet = WorkbookObject.active

    Worksheet.title = "Dashboard"

    CurrentTime = datetime.now(
        INDIA_TIMEZONE
    )

    Total = len(
        Assignments
    )

    Submitted = 0
    Pending = 0
    Upcoming = 0
    Overdue = 0

    BatchStats = {}

    for Assignment in Assignments:

        (
            AssignmentID,
            Batch,
            AssignmentName,
            ReceivedAt,
            Deadline,
            SubmittedAt,
            SubmissionLink,
            DatabaseStatus,
            LastUpdated
        ) = Assignment

        Status = GetCurrentStatus(
            Deadline,
            SubmittedAt
        )

        if Status == "SUBMITTED":

            Submitted += 1

        elif Status == "UPCOMING":

            Upcoming += 1
            Pending += 1

        elif Status == "OVERDUE":

            Overdue += 1
            Pending += 1

        else:

            Pending += 1

        DisplayBatch = GetBatchName(
            Batch
        )

        if DisplayBatch not in BatchStats:

            BatchStats[
                DisplayBatch
            ] = {
                "total": 0,
                "submitted": 0,
                "pending": 0
            }

        BatchStats[
            DisplayBatch
        ]["total"] += 1

        if Status == "SUBMITTED":

            BatchStats[
                DisplayBatch
            ]["submitted"] += 1

        else:

            BatchStats[
                DisplayBatch
            ]["pending"] += 1


    # ========================================================
    # TITLE
    # ========================================================

    Worksheet["A1"] = "ASSIGNMENT TRACKER"

    Worksheet["A1"].font = Font(
        size=22,
        bold=True
    )

    Worksheet["A2"] = (
        "Automatically generated from SQLite database"
    )

    Worksheet["A2"].font = Font(
        italic=True,
        color="6B7280"
    )

    Worksheet["A3"] = (
        "Last Updated"
    )

    Worksheet["B3"] = CurrentTime.strftime(
        "%d %B %Y, %I:%M %p"
    )


    # ========================================================
    # OVERALL SUMMARY
    # ========================================================

    Worksheet["A5"] = "OVERALL SUMMARY"

    Worksheet["A5"].font = Font(
        size=15,
        bold=True
    )

    SummaryHeaders = [
        "Metric",
        "Count"
    ]

    for Column, Value in enumerate(
        SummaryHeaders,
        start=1
    ):

        Cell = Worksheet.cell(
            row=6,
            column=Column
        )

        Cell.value = Value
        Cell.font = Font(
            bold=True,
            color="FFFFFF"
        )
        Cell.fill = PatternFill(
            "solid",
            fgColor="374151"
        )


    SummaryRows = [
        ("Total Assignments", Total),
        ("Submitted", Submitted),
        ("Pending", Pending),
        ("Upcoming", Upcoming),
        ("Overdue", Overdue)
    ]

    for RowIndex, RowData in enumerate(
        SummaryRows,
        start=7
    ):

        Worksheet.cell(
            row=RowIndex,
            column=1
        ).value = RowData[0]

        Worksheet.cell(
            row=RowIndex,
            column=2
        ).value = RowData[1]


    # ========================================================
    # BATCH SUMMARY
    # ========================================================

    StartRow = 14

    Worksheet.cell(
        row=StartRow,
        column=1
    ).value = "BATCH SUMMARY"

    Worksheet.cell(
        row=StartRow,
        column=1
    ).font = Font(
        size=15,
        bold=True
    )


    Headers = [
        "Batch",
        "Total",
        "Submitted",
        "Pending"
    ]

    for Column, Header in enumerate(
        Headers,
        start=1
    ):

        Cell = Worksheet.cell(
            row=StartRow + 1,
            column=Column
        )

        Cell.value = Header
        Cell.font = Font(
            bold=True,
            color="FFFFFF"
        )
        Cell.fill = PatternFill(
            "solid",
            fgColor="374151"
        )


    RowIndex = StartRow + 2

    for Batch, Stats in BatchStats.items():

        Worksheet.cell(
            row=RowIndex,
            column=1
        ).value = Batch

        Worksheet.cell(
            row=RowIndex,
            column=2
        ).value = Stats["total"]

        Worksheet.cell(
            row=RowIndex,
            column=3
        ).value = Stats["submitted"]

        Worksheet.cell(
            row=RowIndex,
            column=4
        ).value = Stats["pending"]

        RowIndex += 1


    Worksheet.column_dimensions["A"].width = 38
    Worksheet.column_dimensions["B"].width = 18
    Worksheet.column_dimensions["C"].width = 18
    Worksheet.column_dimensions["D"].width = 18


# ============================================================
# CREATE ALL ASSIGNMENTS SHEET
# ============================================================

def CreateAllAssignmentsSheet(
    WorkbookObject,
    Assignments
):

    Worksheet = WorkbookObject.create_sheet(
        "All Assignments"
    )

    Headers = [
        "ID",
        "Batch",
        "Assignment",
        "Received",
        "Deadline",
        "Status",
        "Submitted At",
        "Submission Link",
        "Last Updated"
    ]

    Worksheet.append(
        Headers
    )

    for Assignment in Assignments:

        (
            AssignmentID,
            Batch,
            AssignmentName,
            ReceivedAt,
            Deadline,
            SubmittedAt,
            SubmissionLink,
            DatabaseStatus,
            LastUpdated
        ) = Assignment

        DeadlineDate = ParseDeadline(
            Deadline
        )

        SubmissionDate = ParseSubmissionDate(
            SubmittedAt
        )

        Status = GetCurrentStatus(
            Deadline,
            SubmittedAt
        )

        Worksheet.append([
            AssignmentID,
            GetBatchName(Batch),
            f"Assignment {AssignmentName}",
            ReceivedAt,
            FormatDateTime(DeadlineDate),
            Status,
            FormatDateTime(SubmissionDate),
            SubmissionLink or "",
            LastUpdated or ""
        ])


    StyleWorksheet(
        Worksheet
    )

    AddTable(
        Worksheet,
        "AllAssignmentsTable"
    )

    AutoFitColumns(
        Worksheet
    )

    Worksheet.column_dimensions["C"].width = 32
    Worksheet.column_dimensions["H"].width = 55


    # Hyperlinks

    for Row in range(
        2,
        Worksheet.max_row + 1
    ):

        Cell = Worksheet.cell(
            row=Row,
            column=8
        )

        if Cell.value:

            Cell.hyperlink = Cell.value

            Cell.font = Font(
                color="0563C1",
                underline="single"
            )


# ============================================================
# CREATE PENDING SHEET
# ============================================================

def CreatePendingSheet(
    WorkbookObject,
    Assignments
):

    Worksheet = WorkbookObject.create_sheet(
        "Pending"
    )

    Headers = [
        "ID",
        "Batch",
        "Assignment",
        "Deadline",
        "Status"
    ]

    Worksheet.append(
        Headers
    )

    for Assignment in Assignments:

        (
            AssignmentID,
            Batch,
            AssignmentName,
            ReceivedAt,
            Deadline,
            SubmittedAt,
            SubmissionLink,
            DatabaseStatus,
            LastUpdated
        ) = Assignment

        Status = GetCurrentStatus(
            Deadline,
            SubmittedAt
        )

        if Status not in (
            "UPCOMING",
            "OVERDUE"
        ):

            continue

        DeadlineDate = ParseDeadline(
            Deadline
        )

        Worksheet.append([
            AssignmentID,
            GetBatchName(Batch),
            f"Assignment {AssignmentName}",
            FormatDateTime(DeadlineDate),
            Status
        ])


    StyleWorksheet(
        Worksheet
    )

    AddTable(
        Worksheet,
        "PendingAssignmentsTable"
    )

    AutoFitColumns(
        Worksheet
    )

    Worksheet.column_dimensions["C"].width = 32


# ============================================================
# CREATE SUBMITTED SHEET
# ============================================================

def CreateSubmittedSheet(
    WorkbookObject,
    Assignments
):

    Worksheet = WorkbookObject.create_sheet(
        "Submitted"
    )

    Headers = [
        "ID",
        "Batch",
        "Assignment",
        "Deadline",
        "Submitted At",
        "Submission Link"
    ]

    Worksheet.append(
        Headers
    )

    for Assignment in Assignments:

        (
            AssignmentID,
            Batch,
            AssignmentName,
            ReceivedAt,
            Deadline,
            SubmittedAt,
            SubmissionLink,
            DatabaseStatus,
            LastUpdated
        ) = Assignment

        if not SubmittedAt:
            continue

        DeadlineDate = ParseDeadline(
            Deadline
        )

        SubmissionDate = ParseSubmissionDate(
            SubmittedAt
        )

        Worksheet.append([
            AssignmentID,
            GetBatchName(Batch),
            f"Assignment {AssignmentName}",
            FormatDateTime(DeadlineDate),
            FormatDateTime(SubmissionDate),
            SubmissionLink or ""
        ])


    StyleWorksheet(
        Worksheet
    )

    AddTable(
        Worksheet,
        "SubmittedAssignmentsTable"
    )

    AutoFitColumns(
        Worksheet
    )

    Worksheet.column_dimensions["C"].width = 32
    Worksheet.column_dimensions["F"].width = 55


    for Row in range(
        2,
        Worksheet.max_row + 1
    ):

        Cell = Worksheet.cell(
            row=Row,
            column=6
        )

        if Cell.value:

            Cell.hyperlink = Cell.value

            Cell.font = Font(
                color="0563C1",
                underline="single"
            )


# ============================================================
# CREATE EXCEL REPORT
# ============================================================

def GenerateExcelReport():

    try:

        os.makedirs(
            os.path.dirname(
                EXCEL_FILE
            ),
            exist_ok=True
        )

        Assignments = GetAssignments()

        WorkbookObject = Workbook()

        CreateDashboard(
            WorkbookObject,
            Assignments
        )

        CreateAllAssignmentsSheet(
            WorkbookObject,
            Assignments
        )

        CreatePendingSheet(
            WorkbookObject,
            Assignments
        )

        CreateSubmittedSheet(
            WorkbookObject,
            Assignments
        )

        WorkbookObject.save(
            EXCEL_FILE
        )

        print()
        print(
            "Excel report updated successfully:"
        )
        print(
            EXCEL_FILE
        )

        return True

    except PermissionError:

        print()
        print(
            "Excel report could not be updated."
        )

        print(
            "Please close AssignmentTracker.xlsx "
            "and run the tracker again."
        )

        return False

    except Exception as Error:

        print()
        print(
            "Excel report generation failed:"
        )

        print(
            Error
        )

        return False


# ============================================================
# PROGRAM ENTRY POINT
# ============================================================

if __name__ == "__main__":

    GenerateExcelReport()
