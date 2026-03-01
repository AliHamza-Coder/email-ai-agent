import sqlite3
import os
from datetime import datetime
from src.tools import EmailDatabase
from src.crew import EmailAutomationCrew
from src.gmail_service import GmailService

class EmailManager:
    def __init__(self):
        self.db = EmailDatabase()
        self.crew = EmailAutomationCrew()
        self._gmail = None

    @property
    def gmail(self):
        if self._gmail is None:
            self._gmail = GmailService()
        return self._gmail

    def update_knowledge_base(self):
        print("\n" + "🎓" * 20)
        print("   KNOWLEDGE HUB UPDATER")
        print("🎓" * 20)
        try:
            with open("company_info.txt", "r") as f:
                content = f.read()
                print(f"\nCurrent Brain Content:\n{'-'*20}\n{content}\n{'-'*20}")
        except FileNotFoundError:
            print("\n[Brain is empty]")

        print("\nOptions: [1] Add Info  [2] Clear Brain  [3] Back")
        opt = input("Choice: ")
        
        if opt == '1':
            new_info = input("\nEnter new company info: ")
            with open("company_info.txt", "a") as f:
                f.write(f"\n{new_info}")
            print("\n✅ Brain expanded!")
        elif opt == '2':
            with open("company_info.txt", "w") as f:
                f.write("")
            print("\n🧹 Brain cleared.")

    def sync_emails(self):
        print("\n📡 Connecting to Gmail Server...")
        try:
            real_emails = self.gmail.get_unread_emails()
        except Exception as e:
            print(f"❌ Gmail Error: {e}")
            return
        
        print("\n" + "📡 " * 10)
        print("   FETCHING LATEST EMAILS")
        print("📡 " * 10)
        
        if not real_emails:
            print("📭 No unread emails found.")
            return

        print(f"{'SENDER':<30} | {'SUBJECT':<40}")
        print("-" * 73)
        
        new_count = 0
        for e in real_emails:
            status_tag = ""
            if not self.db.is_processed(e['id']):
                self.db.log_email(e['id'], e['sender'], e['subject'], 'PENDING_DRAFT')
                new_count += 1
                status_tag = "\033[92m[NEW]\033[0m"
            else:
                status_tag = "\033[100m[OLD]\033[0m"
                
            print(f"{e['sender'][:28]:<30} | {e['subject'][:38]:<40} {status_tag}")
        
        print("-" * 73)
        print(f"✅ Sync complete. Total synced: {len(real_emails)} | \033[92mNew: {new_count}\033[0m")

    def quick_send(self):
        print("\n" + "✉️ " * 20)
        print("      QUICK AI SEND")
        print("✉️ " * 20)
        recipient = input("To: ")
        subject = input("Subject: ")
        prompt = input("What should the email be about? ")
        
        print("\n🤖 AI is drafting your email...")
        # Direct LLM call — fast, no agent overhead needed for a quick send
        body = self.crew.llm.invoke(
            f"Write a professional, concise business email.\n"
            f"To: {recipient}\nSubject: {subject}\nContext: {prompt}\n\n"
            f"Only output the email body. Do not include headers."
        ).content
        
        print(f"\n--- DRAFT GENERATED FOR {recipient} ---")
        print(f"Subject: {subject}")
        print(f"\n{body}")
        print("-" * 30)
        
        confirm = input("\nSend now? (y/n): ")
        if confirm.lower() == 'y':
            print(f"🚀 Sending via Gmail...")
            sent = self.gmail.send_email(recipient, subject, body)
            if sent:
                print(f"✅ Email sent successfully!")
                self.db.log_email(f"QS_{datetime.now().timestamp()}", recipient, subject, 'SENT')
            else:
                print("❌ Failed to send email.")
        else:
            print("❌ Draft discarded.")

    def process_drafts(self):
        print("\n🤖 Running Agentic Workflow...")
        result = self.crew.kickoff()
        print("\n" + "✨" * 20)
        print("   WORKFLOW COMPLETE")
        print("✨" * 20)
        print(result)
        return result
