# CorpValet Client Intake

A client intake form, automation pipeline, and admin dashboard built for the
CorpValet IT & Automation Intern assessment.

When a client submits the intake form, the app saves the entry to a
database, generates a Word confirmation document, and sends (or simulates)
a confirmation email — all in one request.

## Tech stack

- **Backend:** FastAPI (Python)
- **Templates:** Jinja2 (server-rendered HTML)
- **Database:** SQLite (raw `sqlite3`, no ORM)
- **Document generation:** `python-docx`
- **Email:** `smtplib`, with an automatic simulated-email fallback if no
  SMTP credentials are configured
- **Frontend:** Plain HTML/CSS/JS (no build step)

## Project structure

```
corpvalet-intake/
├── app.py                 # FastAPI routes
├── database.py             # SQLite schema + queries
├── doc_generator.py        # Builds the .docx confirmation document
├── email_service.py        # Sends or simulates the confirmation email
├── validators.py            # Server-side form validation
├── templates/
│   ├── base.html
│   ├── index.html          # Intake form
│   ├── success.html         # Post-submission confirmation
│   └── admin.html           # Admin dashboard
├── static/
│   ├── css/style.css
│   └── js/validation.js     # Client-side validation
├── generated_docs/          # Generated .docx files land here (gitignored)
├── sent_emails/              # Simulated emails land here (gitignored)
├── requirements.txt
├── .env.example
└── EXPLANATION.docx          # Task 4 write-up
```

## Setup

**Requirements:** Python 3.10+

```bash
# 1. Clone and enter the project
git clone <your-repo-url>
cd corpvalet-intake

# 2. Create a virtual environment
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. (Optional) configure real email sending
cp .env.example .env
# then edit .env with real SMTP credentials

# 5. Run the app
uvicorn app:app --reload
```

Visit **http://127.0.0.1:8000** for the intake form and
**http://127.0.0.1:8000/admin** for the dashboard.

The SQLite database (`corpvalet.db`) and the `generated_docs/` /
`sent_emails/` folders are created automatically on first run — nothing
else to set up.

## How it works

1. **Intake form** (`/`) — collects Full Name, Email, Business Name, Entity
   Type, State of Formation, and Registered Agent Required. Every field is
   required; the email must be a valid format. Validation runs both
   client-side (instant feedback) and server-side (the source of truth —
   the client-side check is only ever a convenience).
2. **On submit** (`POST /submit`):
   - Invalid submissions re-render the form with inline errors and the
     user's entries preserved (nothing is lost).
   - Valid submissions are saved to SQLite, a Word confirmation document is
     generated with `python-docx`, and a confirmation email is sent.
3. **Email simulation** — if `SMTP_HOST` / `SMTP_PORT` / `SMTP_USER` /
   `SMTP_PASSWORD` aren't set (or the live send fails for any reason), the
   exact email that would have been sent is written to
   `sent_emails/email_<id>.txt` instead, so the workflow is fully
   demonstrable without needing real credentials.
4. **Admin dashboard** (`/admin`) — lists every submission with Business
   Name, Client Name, Entity Type, State, and Submission Date, plus a link
   to redownload each generated document.

## Notes

- `corpvalet.db`, `generated_docs/*.docx`, and `sent_emails/*.txt` are
  gitignored since they're runtime output, not source.
- No real client data is included in this repo — the dashboard is empty
  until you submit the form yourself.
