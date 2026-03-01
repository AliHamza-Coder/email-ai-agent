import eel
import os
import sys
import sqlite3
from dotenv import load_dotenv

load_dotenv()

# Ensure stdout is utf-8 on Windows
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# ── Setup ───────────────────────────────────────────────────────────────────
eel.init("web")

from src.tools import EmailDatabase
from src.gmail_service import GmailService
from src.crew import EmailAutomationCrew

db = EmailDatabase()
_gmail = None
_crew = None

def get_gmail():
    global _gmail
    if _gmail is None:
        _gmail = GmailService()
    return _gmail

def get_crew():
    global _crew
    if _crew is None:
        _crew = EmailAutomationCrew()
    return _crew

# ── Eel API Functions ────────────────────────────────────────────────────────

@eel.expose
def sync_inbox():
    try:
        emails = get_gmail().get_unread_emails()
        result_emails = []
        for e in emails:
            status = 'OLD' if db.is_processed(e['id']) else 'NEW'
            if status == 'NEW':
                db.log_email(e['id'], e['sender'], e['subject'], 'PENDING_DRAFT')
            result_emails.append({
                'id':      e['id'],
                'sender':  e['sender'],
                'subject': e['subject'],
                'date':    e.get('date', ''),
                'status':  status,
            })
        return {"emails": result_emails}
    except Exception as ex:
        return {"error": str(ex), "emails": []}


@eel.expose
def get_stats():
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM processed_emails")
    total = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM processed_emails WHERE status='NEW'")
    new = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM processed_emails WHERE status='PENDING_DRAFT'")
    pending = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM processed_emails WHERE status='SENT'")
    sent = cur.fetchone()[0]
    conn.close()
    return {"total": total, "new": new, "pending": pending, "sent": sent}


@eel.expose
def draft_email(to, subject, prompt):
    try:
        crew = get_crew()
        body = crew.llm.invoke(
            f"Write a professional, concise business email.\n"
            f"To: {to}\nSubject: {subject}\nContext: {prompt}\n\n"
            f"Only output the email body. Do not include headers or salutation lines like 'Subject:'."
        ).content
        return {"body": body}
    except Exception as ex:
        return {"error": str(ex), "body": ""}


@eel.expose
def send_email(to, subject, body):
    try:
        result = get_gmail().send_email(to, subject, body)
        if result:
            from datetime import datetime
            db.log_email(f"SENT_{datetime.now().timestamp()}", to, subject, "SENT")
            return {"success": True}
        return {"success": False, "error": "Gmail API returned no result"}
    except Exception as ex:
        return {"success": False, "error": str(ex)}


@eel.expose
def run_agent_workflow():
    try:
        crew = get_crew()
        result = crew.kickoff()
        return {"output": str(result)}
    except Exception as ex:
        return {"output": f"Error: {ex}"}


@eel.expose
def get_knowledge():
    try:
        with open("company_info.txt", "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return ""


@eel.expose
def save_knowledge(content):
    with open("company_info.txt", "w", encoding="utf-8") as f:
        f.write(content)
    return True


@eel.expose
def get_system_status():
    groq_ok = bool(os.getenv("GROQ_API_KEY"))
    gmail_ok = os.path.exists("token.json")
    try:
        conn = sqlite3.connect("database.db")
        conn.close()
        db_ok = True
    except Exception:
        db_ok = False
    return {
        "groq":   groq_ok,
        "gmail":  gmail_ok,
        "db":     db_ok,
        "python": sys.version.split()[0],
    }


# ── Launch ───────────────────────────────────────────────────────────────────
def start_ui():
    print("🚀 Launching Email AI Agent web dashboard...")
    eel.start("index.html", size=(1280, 820), port=8765)

if __name__ == "__main__":
    start_ui()
