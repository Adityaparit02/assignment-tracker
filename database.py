import sqlite3

from config import DATABASE_FILE


def GetConnection():

    return sqlite3.connect(
        DATABASE_FILE
    )


def CreateTables():

    Connection = GetConnection()

    Cursor = Connection.cursor()

    Cursor.execute("""
        CREATE TABLE IF NOT EXISTS assignments (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            batch TEXT NOT NULL,

            account TEXT NOT NULL,

            sender TEXT,

            subject TEXT NOT NULL,

            assignment_name TEXT,

            thread_id TEXT UNIQUE,

            message_id TEXT,

            received_at TEXT,

            deadline TEXT,

            submitted_at TEXT,

            submission_link TEXT,

            status TEXT,

            last_updated TEXT
        )
    """)

    Connection.commit()

    Connection.close()


def AssignmentExists(ThreadID):

    Connection = GetConnection()

    Cursor = Connection.cursor()

    Cursor.execute(
        """
        SELECT id
        FROM assignments
        WHERE thread_id = ?
        """,
        (ThreadID,)
    )

    Result = Cursor.fetchone()

    Connection.close()

    return Result is not None


def AddAssignment(
    Batch,
    Account,
    Sender,
    Subject,
    AssignmentName,
    ThreadID,
    MessageID,
    ReceivedAt,
    Deadline
):

    Connection = GetConnection()

    Cursor = Connection.cursor()

    Cursor.execute(
        """
        INSERT INTO assignments (

            batch,
            account,
            sender,
            subject,
            assignment_name,
            thread_id,
            message_id,
            received_at,
            deadline,
            status,
            last_updated

        )

        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, datetime('now'))
        """,

        (
            Batch,
            Account,
            Sender,
            Subject,
            AssignmentName,
            ThreadID,
            MessageID,
            ReceivedAt,
            Deadline,
            "PENDING"
        )
    )

    Connection.commit()

    Connection.close()