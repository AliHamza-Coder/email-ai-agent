import os.path
import base64
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# If modifying these scopes, delete the file token.json.
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly', 'https://www.googleapis.com/auth/gmail.compose']

class GmailService:
    def __init__(self):
        self.creds = None
        # The file token.json stores the user's access and refresh tokens, and is
        # created automatically when the authorization flow completes for the first
        # time.
        if os.path.exists('token.json'):
            self.creds = Credentials.from_authorized_user_file('token.json', SCOPES)
        # If there are no (valid) credentials available, let the user log in.
        if not self.creds or not self.creds.valid:
            if self.creds and self.creds.expired and self.creds.refresh_token:
                self.creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(
                    'credentials.json', SCOPES)
                self.creds = flow.run_local_server(port=0)
            # Save the credentials for the next run
            with open('token.json', 'w') as token:
                token.write(self.creds.to_json())

        self.service = build('gmail', 'v1', credentials=self.creds)

    def get_unread_emails(self):
        """Lists unread emails in the user's mailbox."""
        try:
            results = self.service.users().messages().list(userId='me', labelIds=['INBOX'], q='is:unread').execute()
            messages = results.get('messages', [])

            email_data = []
            if not messages:
                return []
            
            for message in messages:
                msg = self.service.users().messages().get(userId='me', id=message['id']).execute()
                payload = msg.get('payload', {})
                headers = payload.get('headers', [])
                
                subject = "No Subject"
                sender = "Unknown Sender"
                
                for header in headers:
                    if header.get('name') == 'Subject':
                        subject = header.get('value')
                    if header.get('name') == 'From':
                        sender = header.get('value')
                
                email_data.append({
                    'id': message['id'],
                    'sender': sender,
                    'subject': subject
                })
            return email_data

        except HttpError as error:
            print(f'An error occurred: {error}')
            return []

    def send_email(self, recipient, subject, body):
        """Create and send an email."""
        try:
            message = {
                'raw': base64.urlsafe_b64encode(
                    f"To: {recipient}\nSubject: {subject}\n\n{body}".encode('utf-8')
                ).decode('utf-8')
            }
            sent_message = self.service.users().messages().send(userId='me', body=message).execute()
            return sent_message
        except HttpError as error:
            print(f'An error occurred: {error}')
            return None
