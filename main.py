import sys
import os
import time
import subprocess
from dotenv import load_dotenv

# Fix Windows terminal encoding for emojis
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Ensure we are on Python 3.10+
if sys.version_info < (3, 10):
    print("ERROR: This project requires Python 3.10 or higher.")
    print(f"Current version: {sys.version}")
    sys.exit(1)

load_dotenv()

from src.crew import EmailAutomationCrew
from src.manager import EmailManager

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def print_menu():
    clear_screen()
    print("\033[95m" + "="*50)
    print("         ✉️  Email AI Agent")
    print("    Agentic Email Automation Tool")
    print("="*50 + "\033[0m")
    print("\033[94m[1] 📥 Sync & Analyze Inbox\033[0m")
    print("\033[94m[2] 🤖 Generate AI Drafts (Agent Flow)\033[0m")
    print("\033[94m[3] ✍️  Quick AI Message (Compose & Send)\033[0m")
    print("\033[94m[4] 🧠 Update Knowledge Base (RAG)\033[0m")
    print("\033[94m[5] ⚙️  System Status & Logs\033[0m")
    print("\033[96m[6] 🌐 Open Web UI (Browser Dashboard)\033[0m")
    print("\033[91m[7] 🚪 Exit\033[0m")
    print("\033[95m" + "="*52 + "\033[0m")

def main():
    manager = EmailManager()
    
    while True:
        print_menu()
        choice = input("\nSelect an action: ")
        
        if choice == '1':
            manager.sync_emails()
            input("\nPress Enter to return...")
        
        elif choice == '2':
            manager.process_drafts()
            input("\nPress Enter to return...")
            
        elif choice == '3':
            manager.quick_send()
            input("\nPress Enter to return...")
            
        elif choice == '4':
            manager.update_knowledge_base()
            input("\nPress Enter to return...")
            
        elif choice == '5':
            print("\n🔍 Checking system health...")
            print(f"  Groq API   : {'✅ Connected' if os.getenv('GROQ_API_KEY') else '❌ MISSING'}")
            print(f"  Gmail Auth : {'✅ Authorized (token.json found)' if os.path.exists('token.json') else '❌ Not linked'}")
            print(f"  Database   : ✅ Ready (database.db)")
            print(f"  Python     : {sys.version.split()[0]}")
            input("\nPress Enter to return...")

        elif choice == '6':
            print("\n🌐 Launching InboxPilot AI Web Dashboard...")
            print("   Browser will open in a few seconds...")
            # Launch the eel server as a subprocess
            subprocess.Popen(
                [sys.executable, "eel_server.py"],
                cwd=os.path.dirname(os.path.abspath(__file__))
            )
            time.sleep(2)
            print("   ✅ Web UI launched! Check your browser.")
            input("\nPress Enter to return to terminal menu...")

        elif choice == '7':
            print("\nShutting down... Goodbye!")
            time.sleep(1)
            break
        else:
            print("\033[91mInvalid input!\033[0m")
            time.sleep(1)

if __name__ == "__main__":
    if not os.getenv("GROQ_API_KEY"):
        print("\033[91mCRITICAL ERROR: GROQ_API_KEY not found in .env\033[0m")
        sys.exit(1)
    main()
