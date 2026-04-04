#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gmail Watcher - Monitors Gmail for new important emails.

This watcher uses the Gmail API to check for unread, important messages
and creates action files in the Obsidian vault for processing.

Usage:
    python gmail_watcher.py /path/to/vault
    python gmail_watcher.py /path/to/vault --interval 60
    python gmail_watcher.py --auth  # First time authentication
"""

import argparse
import base64
import json
import logging
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional

# Google API imports
try:
    from google.oauth2.credentials import Credentials
    from google.oauth2 import client_config
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
    GOOGLE_AVAILABLE = True
except ImportError:
    GOOGLE_AVAILABLE = False

# Add parent directory to path for base_watcher
sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))
from base_watcher import BaseWatcher


# Gmail API scopes
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']
TOKEN_FILE = Path.home() / '.gmail_token.json'
CREDENTIALS_FILE = Path(__file__).parent / 'gmail_credentials.json'


class GmailMessage:
    """Represents a Gmail message."""
    
    def __init__(self, message_id: str, thread_id: str, payload: Dict):
        self.message_id = message_id
        self.thread_id = thread_id
        self.payload = payload
        self.headers = self._extract_headers()
        self.body = self._extract_body()
    
    def _extract_headers(self) -> Dict[str, str]:
        """Extract email headers."""
        headers = {}
        for header in self.payload.get('headers', []):
            headers[header['name']] = header['value']
        return headers
    
    def _extract_body(self) -> str:
        """Extract email body."""
        def get_part_body(part):
            if 'data' in part['body']:
                return base64.urlsafe_b64decode(part['body']['data']).decode('utf-8', errors='replace')
            for subpart in part.get('parts', []):
                result = get_part_body(subpart)
                if result:
                    return result
            return ''
        
        return get_part_body(self.payload)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'message_id': self.message_id,
            'thread_id': self.thread_id,
            'from': self.headers.get('From', 'Unknown'),
            'to': self.headers.get('To', ''),
            'subject': self.headers.get('Subject', 'No Subject'),
            'date': self.headers.get('Date', ''),
            'snippet': self.payload.get('snippet', ''),
            'body': self.body
        }


class GmailWatcher(BaseWatcher):
    """
    Watcher that monitors Gmail for new important emails.
    """
    
    def __init__(self, vault_path: str, check_interval: int = 120):
        if not GOOGLE_AVAILABLE:
            raise ImportError(
                "Google API libraries not installed. "
                "Install with: pip install google-auth google-auth-oauthlib "
                "google-auth-httplib2 google-api-python-client"
            )
        
        super().__init__(vault_path, check_interval)
        self.service = None
        self.processed_ids: set = set()
        self.keywords = ['urgent', 'asap', 'invoice', 'payment', 'help', 'important']
        
        # Load previously processed message IDs from state
        self._load_state()
    
    def _load_state(self):
        """Load state from disk."""
        state_file = self.vault_path / '.gmail_watcher_state.json'
        if state_file.exists():
            try:
                state = json.loads(state_file.read_text())
                self.processed_ids = set(state.get('processed_ids', []))
                self.logger.info(f'Loaded state: {len(self.processed_ids)} previously processed messages')
            except Exception as e:
                self.logger.warning(f'Could not load state: {e}')
    
    def _save_state(self):
        """Save state to disk."""
        state_file = self.vault_path / '.gmail_watcher_state.json'
        try:
            state = {'processed_ids': list(self.processed_ids)}
            # Keep only last 1000 IDs to prevent unbounded growth
            if len(state['processed_ids']) > 1000:
                state['processed_ids'] = state['processed_ids'][-1000:]
            state_file.write_text(json.dumps(state, indent=2))
        except Exception as e:
            self.logger.warning(f'Could not save state: {e}')
    
    def authenticate(self):
        """Perform OAuth authentication flow."""
        if not CREDENTIALS_FILE.exists():
            print(f"Error: Credentials file not found at {CREDENTIALS_FILE}")
            print("Please download credentials.json from Google Cloud Console")
            return False
        
        try:
            flow = InstalledAppFlow.from_client_secrets_file(
                CREDENTIALS_FILE, SCOPES
            )
            creds = flow.run_local_server(port=0)
            
            # Save token
            TOKEN_FILE.write_text(json.dumps({
                'token': creds.token,
                'refresh_token': creds.refresh_token,
                'token_uri': creds.token_uri,
                'client_id': creds.client_id,
                'client_secret': creds.client_secret,
                'scopes': creds.scopes
            }, indent=2))
            
            print(f"Authentication successful! Token saved to {TOKEN_FILE}")
            return True
        except Exception as e:
            print(f"Authentication failed: {e}")
            return False
    
    def _get_service(self):
        """Get authenticated Gmail service."""
        if self.service:
            return self.service
        
        if not TOKEN_FILE.exists():
            self.logger.error('Token file not found. Run with --auth first.')
            return None
        
        try:
            token_data = json.loads(TOKEN_FILE.read_text())
            creds = Credentials(
                token=token_data.get('token'),
                refresh_token=token_data.get('refresh_token'),
                token_uri=token_data.get('token_uri'),
                client_id=token_data.get('client_id'),
                client_secret=token_data.get('client_secret'),
                scopes=SCOPES
            )
            
            self.service = build('gmail', 'v1', credentials=creds)
            return self.service
        except Exception as e:
            self.logger.error(f'Failed to authenticate: {e}')
            return None
    
    def check_for_updates(self) -> List[GmailMessage]:
        """Check Gmail for new important messages."""
        service = self._get_service()
        if not service:
            return []
        
        try:
            # Search for unread, important messages
            results = service.users().messages().list(
                userId='me',
                q='is:unread is:important',
                maxResults=10
            ).execute()
            
            messages = results.get('messages', [])
            new_messages = []
            
            for msg in messages:
                if msg['id'] not in self.processed_ids:
                    full_msg = service.users().messages().get(
                        userId='me',
                        id=msg['id'],
                        format='full'
                    ).execute()
                    
                    message_obj = GmailMessage(
                        msg['id'],
                        msg['threadId'],
                        full_msg['payload']
                    )
                    new_messages.append(message_obj)
                    self.processed_ids.add(msg['id'])
            
            # Save state
            self._save_state()
            
            return new_messages
            
        except HttpError as e:
            self.logger.error(f'Gmail API error: {e}')
            if e.resp.status == 401:
                self.logger.error('Authentication failed. Run with --auth to re-authenticate.')
            return []
        except Exception as e:
            self.logger.error(f'Error checking Gmail: {e}')
            return []
    
    def create_action_file(self, message: GmailMessage) -> Optional[Path]:
        """Create markdown action file for email."""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        safe_subject = self.sanitize_filename(message.headers.get('Subject', 'No Subject')[:50])
        filename = f'EMAIL_{timestamp}_{safe_subject}.md'
        filepath = self.needs_action / filename
        
        # Determine priority based on keywords
        subject_lower = message.headers.get('Subject', '').lower()
        priority = 'high' if any(kw in subject_lower for kw in self.keywords) else 'normal'
        
        content = f'''---
type: email
from: {message.headers.get('From', 'Unknown')}
to: {message.headers.get('To', '')}
subject: {message.headers.get('Subject', 'No Subject')}
received: {datetime.now().isoformat()}
message_id: {message.message_id}
thread_id: {message.thread_id}
priority: {priority}
status: pending
---

# Email Received

## Header Information

- **From:** {message.headers.get('From', 'Unknown')}
- **To:** {message.headers.get('To', '')}
- **Subject:** {message.headers.get('Subject', 'No Subject')}
- **Date:** {message.headers.get('Date', '')}
- **Message ID:** {message.message_id}

## Email Content

{message.body if message.body else message.payload.get('snippet', 'No content available')}

## Suggested Actions

- [ ] Read and understand the email
- [ ] Determine if reply is needed
- [ ] Reply to sender (if required)
- [ ] Forward to relevant party (if needed)
- [ ] Archive after processing
- [ ] Mark this task as complete

## Notes

*Add any notes about processing this email here.*

---

*Created by GmailWatcher at {self.get_timestamp()}*
'''
        
        try:
            filepath.write_text(content)
            return filepath
        except Exception as e:
            self.logger.error(f'Failed to create action file: {e}')
            return None
    
    def run_once(self):
        """Run a single check cycle."""
        self.logger.info(f'Running single check cycle')
        items = self.check_for_updates()
        if items:
            self.logger.info(f'Found {len(items)} new message(s)')
            for item in items:
                filepath = self.create_action_file(item)
                if filepath:
                    self.logger.info(f'Created action file: {filepath.name}')
        else:
            self.logger.info('No new messages')


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description='Gmail Watcher - Monitor Gmail for new emails')
    parser.add_argument('vault_path', type=str, nargs='?', help='Path to the Obsidian vault root')
    parser.add_argument('--interval', '-i', type=int, default=120, help='Check interval in seconds (default: 120)')
    parser.add_argument('--auth', action='store_true', help='Run authentication flow')
    parser.add_argument('--once', action='store_true', help='Run one check and exit')
    
    args = parser.parse_args()
    
    if args.auth:
        watcher = GmailWatcher(args.vault_path or '.')
        watcher.authenticate()
        return
    
    if not args.vault_path:
        print("Error: vault_path required (unless using --auth)")
        sys.exit(1)
    
    watcher = GmailWatcher(args.vault_path, args.interval)
    
    if args.once:
        watcher.run_once()
    else:
        watcher.run()


if __name__ == '__main__':
    main()
