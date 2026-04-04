#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gmail Watcher - Monitors Gmail for new important emails.

This watcher uses the Gmail API to check for unread, important messages
and creates action files in the Obsidian vault for processing.

Usage:
    python gmail_watcher.py /path/to/vault
    python gmail_watcher.py /path/to/vault --interval 60
    python gmail_watcher.py /path/to/vault --once
    python gmail_watcher.py --auth  # First time authentication

Credentials:
    Place credentials.json in the project root directory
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
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
    GOOGLE_AVAILABLE = True
except ImportError as e:
    GOOGLE_AVAILABLE = False
    print(f"Google API libraries not installed: {e}")
    print("Install with: pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client")

# Add parent directory to path for base_watcher
sys.path.insert(0, str(Path(__file__).parent / 'scripts'))
try:
    from base_watcher import BaseWatcher
except ImportError:
    BaseWatcher = object
    print("Warning: base_watcher.py not found, using base object")


# Gmail API scopes
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']
# Save token in project root directory for easier management
TOKEN_FILE = Path(__file__).parent.parent / 'token.json'

# Look for credentials.json in multiple locations
CREDENTIALS_SEARCH_PATHS = [
    Path(__file__).parent / 'credentials.json',
    Path(__file__).parent.parent / 'credentials.json',
    Path.cwd() / 'credentials.json',
]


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
                try:
                    return base64.urlsafe_b64decode(part['body']['data']).decode('utf-8', errors='replace')
                except:
                    return ''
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


class GmailWatcher(BaseWatcher if BaseWatcher != object else object):
    """
    Watcher that monitors Gmail for new important emails.
    """
    
    def __init__(self, vault_path: str, check_interval: int = 120, credentials_path: Optional[str] = None):
        if not GOOGLE_AVAILABLE:
            raise ImportError(
                "Google API libraries not installed. "
                "Install with: pip install google-auth google-auth-oauthlib "
                "google-auth-httplib2 google-api-python-client"
            )
        
        # Initialize base watcher if available
        if BaseWatcher != object:
            super().__init__(vault_path, check_interval)
        else:
            self.vault_path = Path(vault_path)
            self.needs_action = self.vault_path / 'Needs_Action'
            self.logs = self.vault_path / 'Logs'
            self.check_interval = check_interval
            self.needs_action.mkdir(parents=True, exist_ok=True)
            self.logs.mkdir(parents=True, exist_ok=True)
            self._setup_logging()
        
        self.service = None
        self.processed_ids: set = set()
        self.keywords = ['urgent', 'asap', 'invoice', 'payment', 'help', 'important']
        
        # Find credentials file
        self.credentials_path = None
        if credentials_path:
            self.credentials_path = Path(credentials_path)
        else:
            for path in CREDENTIALS_SEARCH_PATHS:
                if path.exists():
                    self.credentials_path = path
                    break
        
        if not self.credentials_path:
            self.logger.warning('credentials.json not found. Run with --auth first.')
        
        # Load previously processed message IDs from state
        self._load_state()
    
    def _setup_logging(self):
        """Configure logging to file and console."""
        log_file = self.logs / f'gmail_{datetime.now().strftime("%Y-%m-%d")}.log'
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(self.__class__.__name__)
    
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
        if not self.credentials_path or not self.credentials_path.exists():
            print(f"Error: Credentials file not found")
            print(f"Searched in: {[str(p) for p in CREDENTIALS_SEARCH_PATHS]}")
            return False
        
        try:
            print(f"Using credentials from: {self.credentials_path}")
            print("Opening browser for authentication...")
            
            flow = InstalledAppFlow.from_client_secrets_file(
                self.credentials_path, SCOPES
            )
            creds = flow.run_local_server(port=0, open_browser=True)
            
            # Save token
            TOKEN_FILE.write_text(json.dumps({
                'token': creds.token,
                'refresh_token': creds.refresh_token,
                'token_uri': creds.token_uri,
                'client_id': creds.client_id,
                'client_secret': creds.client_secret,
                'scopes': creds.scopes
            }, indent=2))
            
            print("SUCCESS: Authentication successful!")
            print(f"Token saved to: {TOKEN_FILE}")
            print("\nYou can now run the watcher without --auth")
            return True
        except Exception as e:
            print(f"ERROR: Authentication failed: {e}")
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
            
            # Check if token is expired
            if not creds.valid:
                self.logger.info('Token expired, refreshing...')
                if creds.refresh_token:
                    creds.refresh(Request())
                    # Save updated token
                    TOKEN_FILE.write_text(json.dumps({
                        'token': creds.token,
                        'refresh_token': creds.refresh_token,
                        'token_uri': creds.token_uri,
                        'client_id': creds.client_id,
                        'client_secret': creds.client_secret,
                        'scopes': creds.scopes
                    }, indent=2))
                    self.logger.info('Token refreshed successfully')
                else:
                    self.logger.error('No refresh token. Re-authenticate with --auth')
                    return None
            
            self.service = build('gmail', 'v1', credentials=creds)
            self.logger.info('Gmail service connected')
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
            self.logger.debug('Checking for unread important messages...')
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
                    self.logger.info(f"Found new message: {message_obj.headers.get('Subject', 'No Subject')}")
            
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
        safe_subject = self.sanitize_filename(message.headers.get('Subject', 'No Subject')[:50]) if hasattr(self, 'sanitize_filename') else message.headers.get('Subject', 'No Subject')[:50].replace(' ', '_')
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

*Created by GmailWatcher at {self.get_timestamp() if hasattr(self, 'get_timestamp') else datetime.now().isoformat()}*
'''
        
        try:
            filepath.write_text(content)
            self.logger.info(f'Created action file: {filepath.name}')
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
    
    def run(self):
        """Main run loop - check for updates and create action files."""
        self.logger.info(f'Starting {self.__class__.__name__}')
        self.logger.info(f'Vault path: {self.vault_path}')
        self.logger.info(f'Check interval: {self.check_interval}s')
        self.logger.info(f'Credentials: {self.credentials_path}')

        try:
            while True:
                try:
                    items = self.check_for_updates()
                    if items:
                        self.logger.info(f'Found {len(items)} new item(s)')
                        for item in items:
                            filepath = self.create_action_file(item)
                            if filepath:
                                self.logger.info(f'Created action file: {filepath.name}')
                    else:
                        self.logger.debug('No new items')
                except Exception as e:
                    self.logger.error(f'Error processing items: {e}', exc_info=True)

                import time
                time.sleep(self.check_interval)

        except KeyboardInterrupt:
            self.logger.info(f'{self.__class__.__name__} stopped by user')
        except Exception as e:
            self.logger.error(f'Fatal error: {e}', exc_info=True)
            raise


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description='Gmail Watcher - Monitor Gmail for new emails')
    parser.add_argument('vault_path', type=str, nargs='?', help='Path to the Obsidian vault root')
    parser.add_argument('--interval', '-i', type=int, default=120, help='Check interval in seconds (default: 120)')
    parser.add_argument('--auth', action='store_true', help='Run authentication flow')
    parser.add_argument('--once', action='store_true', help='Run one check and exit')
    parser.add_argument('--credentials', type=str, help='Path to credentials.json')
    
    args = parser.parse_args()
    
    if args.auth:
        watcher = GmailWatcher(args.vault_path or '.', credentials_path=args.credentials)
        watcher.authenticate()
        return
    
    if not args.vault_path:
        print("Error: vault_path required (unless using --auth)")
        print("\nUsage:")
        print("  python gmail_watcher.py /path/to/vault")
        print("  python gmail_watcher.py /path/to/vault --once")
        print("  python gmail_watcher.py --auth  # First time setup")
        sys.exit(1)
    
    watcher = GmailWatcher(args.vault_path, args.interval, credentials_path=args.credentials)
    
    if args.once:
        watcher.run_once()
    else:
        watcher.run()


if __name__ == '__main__':
    main()
