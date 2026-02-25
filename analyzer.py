import os
import re
import argparse
import pandas as pd
from googleapiclient.discovery import build
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from langdetect import detect, DetectorFactory

# Ensure reproducible language detection
DetectorFactory.seed = 0

# If modifying these SCOPES, delete the file token.json.
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

def get_gmail_service():
    """Authenticates and returns the Gmail service object."""
    creds = None
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists('credentials.json'):
                print("Error: 'credentials.json' not found. Please follow the setup guide in README.md.")
                return None
            flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        with open('token.json', 'w') as token:
            token.write(creds.to_json())
    return build('gmail', 'v1', credentials=creds)

def fetch_emails(service, query, max_results=1000):
    """Fetches emails matching the query."""
    messages = []
    try:
        response = service.users().messages().list(userId='me', q=query).execute()
        if 'messages' in response:
            messages.extend(response['messages'])

        while 'nextPageToken' in response and len(messages) < max_results:
            page_token = response['nextPageToken']
            response = service.users().messages().list(userId='me', q=query, pageToken=page_token).execute()
            messages.extend(response['messages'])
    except Exception as e:
        print(f"An error occurred during search: {e}")
        return []

    return messages[:max_results]

def get_message_details(service, msg_id):
    """Fetches details for a single message."""
    try:
        msg = service.users().messages().get(userId='me', id=msg_id, format='metadata',
                                              metadataHeaders=['Subject', 'From', 'Date']).execute()
        headers = msg['payload']['headers']
        subject = next((h['value'] for h in headers if h['name'] == 'Subject'), "No Subject")
        sender = next((h['value'] for h in headers if h['name'] == 'From'), "Unknown")
        date = next((h['value'] for h in headers if h['name'] == 'Date'), None)
        snippet = msg.get('snippet', '')
        return {'subject': subject, 'from': sender, 'date': date, 'snippet': snippet}
    except Exception as e:
        print(f"Error fetching message {msg_id}: {e}")
        return None

def extract_tags(subject):
    """Extracts tags like [CV], [JOB] from the subject."""
    tags = re.findall(r'\[(.*?)\]', subject)
    return [t.upper() for t in tags]

def detect_language(text):
    """Detects the language of the text."""
    if not text or len(text.strip()) < 10:
        return "Unknown"
    try:
        return detect(text)
    except:
        return "Unknown"

def main():
    parser = argparse.ArgumentParser(description="Analyze Gmail mailing list data.")
    parser.add_argument("--query", required=True, help="Gmail search query")
    parser.add_argument("--limit", type=int, default=100, help="Maximum number of emails to analyze")
    args = parser.parse_args()

    service = get_gmail_service()
    if not service:
        return

    print(f"Searching for: {args.query}")
    messages = fetch_emails(service, args.query, max_results=args.limit)
    print(f"Found {len(messages)} messages. Fetching details...")

    data = []
    for m in messages:
        details = get_message_details(service, m['id'])
        if details:
            details['tags'] = extract_tags(details['subject'])
            details['lang'] = detect_language(details['snippet'])
            data.append(details)

    df = pd.DataFrame(data)
    if df.empty:
        print("No data found to analyze.")
        return

    # Convert date to datetime
    df['date'] = pd.to_datetime(df['date'], errors='coerce', utc=True)
    df['year'] = df['date'].dt.year

    print("\n" + "="*30)
    print("ANALYSIS REPORT")
    print("="*30)

    print("\n--- Emails per Year ---")
    print(df['year'].value_counts().sort_index())

    print("\n--- Language Distribution ---")
    print(df['lang'].value_counts().head(10))

    print("\n--- Top Subject Tags ---")
    all_tags = [tag for sublist in df['tags'] for tag in sublist]
    if all_tags:
        print(pd.Series(all_tags).value_counts().head(10))
    else:
        print("No tags found.")

    print("\n--- Top Contributors ---")
    print(df['from'].value_counts().head(10))

    # Export to CSV
    df.to_csv('analysis_results.csv', index=False)
    print(f"\nSaved detailed analysis to 'analysis_results.csv'")

if __name__ == "__main__":
    main()
