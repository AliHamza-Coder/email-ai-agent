import sqlite3
import os
from datetime import datetime

class EmailDatabase:
    def __init__(self, db_path="database.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS processed_emails (
                email_id TEXT PRIMARY KEY,
                sender_email TEXT,
                subject TEXT,
                status TEXT,
                processed_at TIMESTAMP
            )
        ''')
        conn.commit()
        conn.close()

    def is_processed(self, email_id):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT 1 FROM processed_emails WHERE email_id = ?', (email_id,))
        result = cursor.fetchone()
        conn.close()
        return result is not None

    def log_email(self, email_id, sender_email, subject, status):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT OR REPLACE INTO processed_emails (email_id, sender_email, subject, status, processed_at)
            VALUES (?, ?, ?, ?, ?)
        ''', (email_id, sender_email, subject, status, datetime.now()))
        conn.commit()
        conn.close()

# Note: For real Gmail integration, we would use google-auth and google-api-python-client.
# Since the credentials provided are incomplete, I will provide a structure for it.
# You would normally use the CrewAI GmailTool here.
