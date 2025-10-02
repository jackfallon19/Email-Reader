#!/usr/bin/env python3
"""
Gmail Email Cleaner - Gmail API

This script uses Gmail API to:
1. Mark all unread emails as read
2. Delete all draft emails

Setup Instructions:
1. Go to https://console.cloud.google.com/
2. Create a new project or select existing project
3. Enable Gmail API for your project
4. Create OAuth2 credentials (Desktop application)
5. Download the credentials.json file
6. Place credentials.json in the same folder as this script
7. Run the script - it will open a browser for first-time authentication

Required Python packages:
pip3 install google-api-python-client google-auth google-auth-oauthlib google-auth-httplib2
"""

import os
import json
import pickle
from typing import List, Dict
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# Gmail API scopes needed for reading and modifying emails
SCOPES = ['https://www.googleapis.com/auth/gmail.modify']

class GmailEmailCleaner:
    def __init__(self):
        self.service = None
        self.credentials_file = "credentials.json"
        self.token_file = "token.pickle"

    def authenticate(self) -> bool:
        """Authenticate with Gmail API using OAuth2"""
        creds = None

        # Check if we have saved credentials
        if os.path.exists(self.token_file):
            with open(self.token_file, 'rb') as token:
                creds = pickle.load(token)

        # If there are no valid credentials, get new ones
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                print("🔄 Refreshing expired credentials...")
                creds.refresh(Request())
            else:
                if not os.path.exists(self.credentials_file):
                    print(f"❌ Error: {self.credentials_file} not found!")
                    print("Please download your OAuth2 credentials file from Google Cloud Console")
                    print("and save it as 'credentials.json' in this directory.")
                    return False

                print("🔐 Opening browser for Gmail authentication...")
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.credentials_file, SCOPES)
                creds = flow.run_local_server(port=0)

            # Save credentials for next run
            with open(self.token_file, 'wb') as token:
                pickle.dump(creds, token)

        try:
            # Build the Gmail service
            self.service = build('gmail', 'v1', credentials=creds)

            # Test the connection
            profile = self.service.users().getProfile(userId='me').execute()
            email_address = profile.get('emailAddress', 'Unknown')
            print(f"✅ Successfully connected to Gmail: {email_address}")
            return True

        except HttpError as error:
            print(f"❌ Gmail API error: {error}")
            return False
        except Exception as e:
            print(f"❌ Authentication error: {str(e)}")
            return False

    def get_unread_emails(self) -> List[str]:
        """Get ALL unread email IDs (handles pagination for large inboxes)"""
        try:
            all_email_ids = []
            next_page_token = None
            page_count = 0

            print("🔍 Searching for unread emails...")

            while True:
                page_count += 1
                print(f"   📄 Processing page {page_count}...")

                # Search for unread emails with pagination
                query = 'is:unread'
                request_params = {
                    'userId': 'me',
                    'q': query,
                    'maxResults': 500  # Maximum allowed per page
                }

                if next_page_token:
                    request_params['pageToken'] = next_page_token

                result = self.service.users().messages().list(**request_params).execute()

                messages = result.get('messages', [])
                page_email_ids = [msg['id'] for msg in messages]
                all_email_ids.extend(page_email_ids)

                print(f"   ✅ Found {len(page_email_ids)} unread emails on page {page_count}")

                # Check if there's a next page
                next_page_token = result.get('nextPageToken')
                if not next_page_token:
                    break

            print(f"📧 TOTAL unread emails found: {len(all_email_ids)} across {page_count} pages")
            return all_email_ids

        except HttpError as error:
            print(f"❌ Error getting unread emails: {error}")
            return []

    def mark_email_as_read(self, email_id: str) -> bool:
        """Mark a specific email as read"""
        try:
            # Remove the UNREAD label to mark as read
            self.service.users().messages().modify(
                userId='me',
                id=email_id,
                body={'removeLabelIds': ['UNREAD']}
            ).execute()
            return True

        except HttpError as error:
            print(f"❌ Error marking email {email_id} as read: {error}")
            return False

    def mark_all_emails_as_read(self) -> int:
        """Mark all unread emails as read"""
        unread_ids = self.get_unread_emails()
        if not unread_ids:
            print("✅ No unread emails found")
            return 0

        success_count = 0
        for email_id in unread_ids:
            if self.mark_email_as_read(email_id):
                success_count += 1
                print(f"✅ Marked email as read: {email_id}")
            else:
                print(f"❌ Failed to mark email as read: {email_id}")

        print(f"📊 Successfully marked {success_count} out of {len(unread_ids)} emails as read")
        return success_count

    def get_draft_emails(self) -> List[str]:
        """Get ALL draft email IDs (handles pagination)"""
        try:
            all_draft_ids = []
            next_page_token = None
            page_count = 0

            print("🔍 Searching for draft emails...")

            while True:
                page_count += 1
                print(f"   📄 Processing drafts page {page_count}...")

                request_params = {
                    'userId': 'me',
                    'maxResults': 500
                }

                if next_page_token:
                    request_params['pageToken'] = next_page_token

                result = self.service.users().drafts().list(**request_params).execute()
                drafts = result.get('drafts', [])

                page_draft_ids = [draft['id'] for draft in drafts]
                all_draft_ids.extend(page_draft_ids)

                print(f"   ✅ Found {len(page_draft_ids)} drafts on page {page_count}")

                # Check if there's a next page
                next_page_token = result.get('nextPageToken')
                if not next_page_token:
                    break

            print(f"📝 TOTAL draft emails found: {len(all_draft_ids)} across {page_count} pages")
            return all_draft_ids

        except HttpError as error:
            print(f"❌ Error getting draft emails: {error}")
            return []

    def delete_draft(self, draft_id: str) -> bool:
        """Delete a specific draft email"""
        try:
            self.service.users().drafts().delete(
                userId='me',
                id=draft_id
            ).execute()
            return True

        except HttpError as error:
            print(f"❌ Error deleting draft {draft_id}: {error}")
            return False

    def delete_all_drafts(self) -> int:
        """Delete all draft emails"""
        draft_ids = self.get_draft_emails()
        if not draft_ids:
            print("✅ No draft emails found")
            return 0

        success_count = 0
        for draft_id in draft_ids:
            if self.delete_draft(draft_id):
                success_count += 1
                print(f"🗑️  Deleted draft: {draft_id}")
            else:
                print(f"❌ Failed to delete draft: {draft_id}")

        print(f"📊 Successfully deleted {success_count} out of {len(draft_ids)} draft emails")
        return success_count

    def cleanup_inbox(self):
        """Main function to clean up Gmail inbox"""
        print("🚀 Starting Gmail inbox cleanup...")

        if not self.authenticate():
            print("❌ Authentication failed. Please check your setup.")
            return False

        print("\n📧 Processing unread emails...")
        read_count = self.mark_all_emails_as_read()

        print("\n📝 Processing draft emails...")
        deleted_count = self.delete_all_drafts()

        print(f"\n✅ Cleanup complete!")
        print(f"📊 Summary:")
        print(f"   - Emails marked as read: {read_count}")
        print(f"   - Draft emails deleted: {deleted_count}")

        return True

def main():
    """Main function"""
    print("🔧 Gmail Email Cleaner - Gmail API")
    print("=" * 50)

    cleaner = GmailEmailCleaner()

    try:
        cleaner.cleanup_inbox()
    except KeyboardInterrupt:
        print("\n\n⏹️  Operation cancelled by user")
    except Exception as e:
        print(f"\n❌ Unexpected error: {str(e)}")

if __name__ == "__main__":
    main()