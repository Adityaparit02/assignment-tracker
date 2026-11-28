# Copy this file to config.py and fill in your own values.
BATCHES = {

    "C Programming": {

        "account": "account1",

        "sender": "your-email@example.com",

        "subject_keyword": "Assignment"

    },

    "Python Machine Learning": {

        "account": "account2",

        "sender": "your-email@example.com",

        "subject_keyword": "Assignment"

    }

}


ACCOUNTS = {

    "account1": {

        "email": "your-email@example.com",

        "token": "tokens/test_token.json"

    },

    "account2": {

        "email": "your-email@example.com",

        "token": "tokens/python_ml_token.json"

    }

}


# ============================================================
# EMAIL REPORT CONFIGURATION
# ============================================================

SEND_ACCOUNT = {

    "email": "your-email@example.com",

    "token": "tokens/send_token.json"

}


RECIPIENTS = [

    "your-email@example.com",
    "your-email@example.com"

]


DATABASE_FILE = "data/assignments.db"


# ============================================================
# DISPLAY BATCH NAME
# ============================================================

def GetDisplayBatchName(Batch):

    if Batch == "C Programming":

        return "Pre Placement Activity (PPA)"

    if Batch == "Python Machine Learning":

        return "Python Machine Learning"

    return Batch
