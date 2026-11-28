# Assignment Tracker — Gmail Automation

A Python automation system that monitors Gmail for new assignments and submissions, tracks deadlines in SQLite, and reports progress through a terminal dashboard, a Tkinter pop-up and HTML email reports.

## Features
- Batch-wise assignment detection from Gmail using the **Gmail API + OAuth 2.0**
- Submission tracking, deadline management and progress calculation stored in **SQLite**
- **Rich**-powered CLI dashboard and a **Tkinter** deadline pop-up
- HTML email reports and Excel reports sent to multiple recipients

## Tech stack
Python · Gmail API · Google OAuth 2.0 · SQLite · Tkinter · Rich · HTML/CSS

## Setup
```bash
pip install google-api-python-client google-auth-oauthlib rich openpyxl
cp config.example.py config.py      # add your batches, accounts and recipients
python setup_database.py
python main.py
```
Place your own Google OAuth client file and tokens locally; they are git-ignored and never committed.

![Architecture](Documentation/mermaid-diagram.png)

## Author

**Aditya Namdeo Parit** · B.Tech CSE (Hons. AI & ML), KIT's College of Engineering, Kolhapur  
GitHub: [Adityaparit02](https://github.com/Adityaparit02) · LinkedIn: [aditya-parit-3702a4232](https://www.linkedin.com/in/aditya-parit-3702a4232)
