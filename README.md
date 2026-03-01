<div align="center">

# ✉️ Email AI Agent

### Agentic Email Automation Tool

**An agentic AI system that reads, drafts, and sends emails through Gmail — powered by CrewAI, Groq (Llama 3.3), and a premium web dashboard.**

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)](https://python.org)
[![CrewAI](https://img.shields.io/badge/CrewAI-Agentic-purple)](https://crewai.com)
[![Groq](https://img.shields.io/badge/Groq-Llama%203.3-orange)](https://console.groq.com)
[![Gmail API](https://img.shields.io/badge/Gmail-API%20Enabled-red?logo=gmail)](https://console.cloud.google.com)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)

</div>

---

## 🎯 What It Does

InboxPilot AI is a fully agentic email automation tool. You configure it once with your Gmail and Groq credentials, and it:

- 📥 **Reads your Gmail inbox** in real-time via Google API
- 🤖 **Runs a 4-step AI agent pipeline** (Search → Analyze → Draft → Review)
- ✍️ **Composes AI-generated emails** on demand with a single prompt
- 🚀 **Sends emails directly** through your Gmail account
- 🧠 **Uses a local knowledge base** (RAG) so replies are always accurate to your business
- 🗄️ **Tracks all processed emails** in SQLite to prevent duplicate replies
- 🌐 **Opens a premium web dashboard** in your browser

---

## ✨ Features

| Feature             | Description                                                                   |
| ------------------- | ----------------------------------------------------------------------------- |
| 📥 Live Inbox Sync  | Fetches unread Gmail in real-time. Shows sender, subject, and NEW/OLD status  |
| 🤖 Agent Workflow   | 4-step CrewAI pipeline with animated progress in the web UI                   |
| ✍️ Quick AI Compose | Enter a prompt → get a full professional draft → send with one click          |
| 🧠 Knowledge Base   | Edit `company_info.txt` from the UI to update what the AI knows about you     |
| 🗄️ SQLite Tracker   | Never replies to the same email twice                                         |
| 🌐 Web Dashboard    | Beautiful dark-mode browser UI with live stats, tables, and an agent terminal |
| 💻 Terminal Menu    | Full CLI menu for power users who prefer the terminal                         |

---

## 🛠️ Setup Guide

### Prerequisites

- Python **3.10 or higher** (`python --version` to check)
- A Gmail account with **Gmail API enabled**
- A **Groq API key** (free)

---

### Step 1 — Clone the Repository

```bash
git clone https://github.com/AliHamza-Coder/email-ai-agent.git
cd email-ai-agent
```

---

### Step 2 — Create & Activate Virtual Environment

```powershell
# Windows PowerShell
python -m venv venv312
.\venv312\Scripts\activate
```

```bash
# macOS / Linux
python3 -m venv venv312
source venv312/bin/activate
```

---

### Step 3 — Install Dependencies

```bash
pip install -r requirements.txt
```

---

### Step 4 — Get Your Groq API Key

1. Go to [console.groq.com](https://console.groq.com)
2. Sign up or log in
3. Navigate to **API Keys** → **Create API Key**
4. Copy the key (starts with `gsk_...`)

---

### Step 5 — Configure Environment Variables

Copy the example file and fill in your key:

```bash
cp .env.example .env
```

Open `.env` and set your key:

```env
GROQ_API_KEY=gsk_your_actual_groq_key_here
```

---

### Step 6 — Set Up Gmail API

1. **Go to Google Cloud Console**: [console.cloud.google.com](https://console.cloud.google.com)
2. **Create a project** (or select an existing one)
3. **Enable Gmail API**:
   - Navigate to **APIs & Services → Library**
   - Search for `Gmail API` → click **Enable**
4. **Create OAuth Credentials**:
   - Go to **APIs & Services → Credentials**
   - Click **+ Create Credentials → OAuth Client ID**
   - Application type: **Desktop App**
   - Give it a name (e.g. `InboxPilot`) → **Create**
   - Click **Download JSON**
   - Rename the downloaded file to **`credentials.json`**
   - Place it in the **project root folder**
5. **Add yourself as a Test User**:
   - Go to **APIs & Services → OAuth Consent Screen**
   - Scroll to **Test users → + ADD USERS**
   - Add your Gmail address → **Save**

---

### Step 7 — Customize Your Knowledge Base

Edit `company_info.txt` to describe your business. This is what the AI uses to draft smart, relevant replies:

```text
Company Name: Your Company Name
Services: List your main services
Contact: hello@yourcompany.com
Tone: Professional and friendly
```

---

### Step 8 — Run the App

```powershell
# Windows
.\venv312\Scripts\python.exe main.py
```

```bash
# macOS / Linux
python main.py
```

> **First run:** A browser window will open for Google OAuth. If you see "This app isn't verified", click **Advanced → Proceed**. After authorizing, a `token.json` file is saved — you won't need to log in again.

---

## �️ Usage

### Terminal Menu

```
╔════════════════════════════════════════════════════╗
║    ✉️  InboxPilot AI — Email Automation Pro Agent  ║
╚════════════════════════════════════════════════════╝
[1] 📥 Sync & Analyze Inbox
[2] 🤖 Generate AI Drafts (Agent Flow)
[3] ✍️  Quick AI Message (Compose & Send)
[4] 🧠 Update Knowledge Base (RAG)
[5] ⚙️  System Status & Logs
[6] 🌐 Open Web UI (Browser Dashboard)
[7] 🚪 Exit
```

### Web Dashboard (Option 6)

Launches a premium browser UI at `http://localhost:8765` with:

- Live inbox table with status badges
- AI email composer with draft preview
- Animated CrewAI agent pipeline view
- Knowledge base editor
- System health dashboard

Or launch directly:

```bash
python eel_server.py
```

---

## 📁 Project Structure

```
inboxpilot-ai/
├── main.py                  # Terminal UI & menu
├── eel_server.py            # Web UI backend (Python ↔ Browser bridge)
├── company_info.txt         # AI knowledge base (edit this!)
├── requirements.txt         # Python dependencies
├── .env.example             # Template for environment variables
├── .gitignore
│
├── config/
│   ├── agents.yaml          # Agent role, goal, and backstory
│   └── tasks.yaml           # Task descriptions for CrewAI
│
├── src/
│   ├── crew.py              # CrewAI agents, tasks, and tools
│   ├── gmail_service.py     # Gmail API: read, send, OAuth
│   ├── manager.py           # High-level workflow logic
│   └── tools.py             # SQLite email tracker
│
└── web/                     # Browser UI (HTML / CSS / JS)
    ├── index.html
    ├── css/styles.css
    └── js/app.js
```

---

## ⚠️ Files NOT Included (Create Locally)

| File               | Purpose              | How to Get It                      |
| ------------------ | -------------------- | ---------------------------------- |
| `.env`             | Your API key         | Copy `.env.example`, fill in key   |
| `credentials.json` | Google OAuth secrets | Download from Google Cloud Console |
| `token.json`       | Gmail auth session   | Auto-created on first login        |
| `database.db`      | Email tracking DB    | Auto-created at runtime            |

---

## 🔧 Tech Stack

| Layer              | Technology                                                            |
| ------------------ | --------------------------------------------------------------------- |
| AI Agent Framework | [CrewAI](https://crewai.com)                                          |
| LLM                | Llama 3.3-70b via [Groq](https://groq.com)                            |
| Email Integration  | Gmail API + `google-auth-oauthlib`                                    |
| Web UI             | Python [Eel](https://github.com/python-eel/Eel) + Vanilla HTML/CSS/JS |
| Vector Storage     | Local `company_info.txt` (RAG)                                        |
| Persistence        | SQLite via `sqlite3`                                                  |

---

## 👨‍💻 Author

**Ali Hamza** · [github.com/AliHamza-Coder](https://github.com/AliHamza-Coder)

🔗 **Repo**: [github.com/AliHamza-Coder/email-ai-agent](https://github.com/AliHamza-Coder/email-ai-agent)

---

## 📄 License

This project is licensed under the MIT License.
