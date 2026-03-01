from crewai import Agent, Crew, Process, Task
import yaml
import os
from langchain_groq import ChatGroq
from dotenv import load_dotenv
from crewai.tools import BaseTool
from pydantic import Field
from src.gmail_service import GmailService

load_dotenv()

# ─── Custom CrewAI-compatible Gmail Tools ───────────────────────────────────

class GmailSearchTool(BaseTool):
    name: str = "search_gmail_inbox"
    description: str = "Search Gmail inbox for unread emails. Returns sender, subject, and a snippet."
    gmail: GmailService = Field(default_factory=GmailService)

    def _run(self, query: str = "is:unread") -> str:
        emails = self.gmail.get_unread_emails()
        if not emails:
            return "No unread emails found."
        result = ""
        for e in emails:
            result += f"ID: {e['id']} | From: {e['sender']} | Subject: {e['subject']}\n"
        return result


class GmailSendTool(BaseTool):
    name: str = "send_gmail_email"
    description: str = "Send an email via Gmail. Input must be formatted as: TO:email | SUBJECT:subject | BODY:body"
    gmail: GmailService = Field(default_factory=GmailService)

    def _run(self, message: str) -> str:
        try:
            parts = {p.split(":", 1)[0].strip(): p.split(":", 1)[1].strip() for p in message.split(" | ")}
            result = self.gmail.send_email(parts["TO"], parts["SUBJECT"], parts["BODY"])
            if result:
                return f"✅ Email sent successfully to {parts['TO']}."
            return "❌ Failed to send email."
        except Exception as e:
            return f"Error parsing message or sending email: {e}"


# ─── Crew Definition ─────────────────────────────────────────────────────────

class EmailAutomationCrew:
    def __init__(self):
        self.config_path = "config"
        self.agents_config = self._load_yaml("agents.yaml")
        self.tasks_config = self._load_yaml("tasks.yaml")
        self.llm = ChatGroq(
            model="llama-3.3-70b-versatile",
            groq_api_key=os.getenv("GROQ_API_KEY")
        )
        # Native CrewAI-compatible Gmail tools
        self.gmail_tools = [GmailSearchTool(), GmailSendTool()]

    def _load_yaml(self, filename):
        path = os.path.join(self.config_path, filename)
        with open(path, 'r') as f:
            return yaml.safe_load(f)

    def customer_relations_agent(self):
        config = self.agents_config['customer_relations_agent']
        return Agent(
            role=config['role'],
            goal=config['goal'],
            backstory=config['backstory'],
            llm=self.llm,
            verbose=True,
            allow_delegation=False,
            tools=self.gmail_tools
        )

    def read_and_summarize_task(self, agent):
        config = self.tasks_config['read_and_summarize']
        return Task(
            description=config['description'],
            expected_output=config['expected_output'],
            agent=agent
        )

    def draft_response_task(self, agent):
        config = self.tasks_config['draft_response']
        kb_content = ""
        try:
            with open("company_info.txt", "r") as f:
                kb_content = f.read()
        except FileNotFoundError:
            kb_content = "No company info available."

        description = config['description'] + f"\n\nKNOWLEDGE BASE FOR CONTEXT:\n{kb_content}"
        return Task(
            description=description,
            expected_output=config['expected_output'],
            agent=agent
        )

    def final_review_task(self, agent):
        config = self.tasks_config['final_review']
        return Task(
            description=config['description'],
            expected_output=config['expected_output'],
            agent=agent
        )

    def kickoff(self):
        agent = self.customer_relations_agent()
        tasks = [
            self.read_and_summarize_task(agent),
            self.draft_response_task(agent),
            self.final_review_task(agent)
        ]
        crew = Crew(
            agents=[agent],
            tasks=tasks,
            process=Process.sequential,
            verbose=True
        )
        return crew.kickoff()
