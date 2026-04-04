#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LinkedIn Watcher - Monitors LinkedIn for new messages and notifications.

This watcher uses Playwright to automate LinkedIn Web and check for:
- New messages from connections
- Connection requests
- Job alerts
- Engagement notifications (likes, comments)

Creates action files in Obsidian vault for important notifications.

Usage:
    python linkedin_watcher.py /path/to/vault
    python linkedin_watcher.py /path/to/vault --interval 300
    python linkedin_watcher.py /path/to/vault --once
    python linkedin_watcher.py --login  # First time authentication

⚠️ WARNING: LinkedIn may detect and restrict automated access.
"""

import argparse
import json
import logging
import os
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional

# Playwright imports
try:
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    print("Playwright not installed. Install with: pip install playwright")
    print("Then run: playwright install chromium")

# dotenv for environment variables
try:
    from dotenv import load_dotenv
    load_dotenv()
    DOTENV_AVAILABLE = True
except ImportError:
    DOTENV_AVAILABLE = False

# Add parent directory to path for base_watcher
sys.path.insert(0, str(Path(__file__).parent / 'scripts'))
try:
    from base_watcher import BaseWatcher
except ImportError:
    BaseWatcher = object


class LinkedInNotification:
    """Represents a LinkedIn notification or message."""
    
    def __init__(self, notification_type: str, from_user: str, content: str, timestamp: datetime):
        self.notification_type = notification_type
        self.from_user = from_user
        self.content = content
        self.timestamp = timestamp
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'type': self.notification_type,
            'from': self.from_user,
            'content': self.content,
            'timestamp': self.timestamp.isoformat()
        }


class LinkedInWatcher(BaseWatcher if BaseWatcher != object else object):
    """
    Watcher that monitors LinkedIn for new messages and notifications.
    """
    
    def __init__(self, vault_path: str, check_interval: int = 300):
        if not PLAYWRIGHT_AVAILABLE:
            raise ImportError("Playwright not installed")
        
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
        
        self.session_path = self.vault_path / '.linkedin_session'
        self.session_path.mkdir(parents=True, exist_ok=True)
        
        # Credentials from environment
        self.email = os.getenv('LINKEDIN_EMAIL', '')
        self.password = os.getenv('LINKEDIN_PASSWORD', '')
        
        # Keywords to filter important notifications
        self.keywords = ['urgent', 'asap', 'opportunity', 'job', 'interview', 'hiring', 'project', 'freelance']
        
        # Track processed notifications
        self.processed_hashes: set = set()
        self._load_state()
    
    def _setup_logging(self):
        """Configure logging."""
        log_file = self.logs / f'linkedin_{datetime.now().strftime("%Y-%m-%d")}.log'
        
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
        state_file = self.vault_path / '.linkedin_watcher_state.json'
        if state_file.exists():
            try:
                state = json.loads(state_file.read_text())
                self.processed_hashes = set(state.get('processed_hashes', []))
                self.logger.info(f'Loaded state: {len(self.processed_hashes)} previously processed notifications')
            except Exception as e:
                self.logger.warning(f'Could not load state: {e}')
    
    def _save_state(self):
        """Save state to disk."""
        state_file = self.vault_path / '.linkedin_watcher_state.json'
        try:
            state = {'processed_hashes': list(self.processed_hashes)}
            # Keep only last 500 hashes
            if len(state['processed_hashes']) > 500:
                state['processed_hashes'] = state['processed_hashes'][-500:]
            state_file.write_text(json.dumps(state, indent=2))
        except Exception as e:
            self.logger.warning(f'Could not save state: {e}')
    
    def _message_hash(self, from_user: str, content: str) -> str:
        """Create unique hash for deduplication."""
        import hashlib
        content_str = f"{from_user}:{content}"
        return hashlib.md5(content_str.encode()).hexdigest()
    
    def login(self):
        """Login to LinkedIn and save session."""
        if not self.email or not self.password:
            self.logger.error('LinkedIn credentials not set')
            print("\n⚠️  LinkedIn credentials required!")
            print("Create .env file with:")
            print("  LINKEDIN_EMAIL=your@email.com")
            print("  LINKEDIN_PASSWORD=your_password")
            return False
        
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch_persistent_context(
                    self.session_path,
                    headless=False,
                    args=['--disable-blink-features=AutomationControlled']
                )
                
                page = browser.pages[0] if browser.pages else browser.new_page()
                
                self.logger.info('Navigating to LinkedIn login...')
                page.goto('https://www.linkedin.com/login', timeout=60000)
                
                try:
                    page.wait_for_selector('#username', timeout=10000)
                    
                    self.logger.info('Entering credentials...')
                    page.fill('#username', self.email)
                    page.fill('#password', self.password)
                    page.click('button[type="submit"]')
                    
                    try:
                        page.wait_for_url('https://www.linkedin.com/feed/*', timeout=60000)
                        self.logger.info('SUCCESS: Login successful!')
                        time.sleep(2)
                        browser.close()
                        return True
                    except PlaywrightTimeout:
                        self.logger.info('Waiting for manual 2FA...')
                        try:
                            page.wait_for_url('https://www.linkedin.com/feed/*', timeout=60000)
                            self.logger.info('SUCCESS: Login after 2FA!')
                            time.sleep(2)
                            browser.close()
                            return True
                        except PlaywrightTimeout:
                            self.logger.error('Login timed out')
                            browser.close()
                            return False
                            
                except PlaywrightTimeout:
                    self.logger.error('Login form not found')
                    browser.close()
                    return False
                    
        except Exception as e:
            self.logger.error(f'Login error: {e}')
            return False
    
    def check_for_updates(self) -> List[LinkedInNotification]:
        """Check LinkedIn for new messages and notifications."""
        notifications = []
        
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch_persistent_context(
                    self.session_path,
                    headless=True,
                    args=['--disable-blink-features=AutomationControlled']
                )
                
                page = browser.pages[0] if browser.pages else browser.new_page()
                
                # Navigate to LinkedIn
                self.logger.info('Navigating to LinkedIn...')
                page.goto('https://www.linkedin.com/', timeout=60000)
                
                # Wait for feed to load
                try:
                    page.wait_for_selector('[data-control-name="feed_updates"]', timeout=15000)
                    self.logger.info('LinkedIn feed loaded')
                except PlaywrightTimeout:
                    # May need to login
                    self.logger.warning('Feed not loaded, may need to login')
                    browser.close()
                    return notifications
                
                time.sleep(3)  # Let page fully load
                
                # Check for notifications bell
                try:
                    # Click notifications bell
                    notifications_btn = page.locator('[aria-label="Notifications"]').first
                    if notifications_btn.is_visible():
                        self.logger.info('Checking notifications...')
                        
                        # Get notification count if available
                        try:
                            count_badge = page.locator('.notification-badge')
                            if count_badge.is_visible():
                                count_text = count_badge.inner_text()
                                self.logger.info(f'Notification badge: {count_text}')
                        except:
                            pass
                        
                        # Click to open notifications panel
                        try:
                            notifications_btn.click()
                            time.sleep(2)
                            
                            # Extract notifications
                            notification_elements = page.query_selector_all('.notifications-list__item')[:5]
                            
                            for elem in notification_elements:
                                try:
                                    # Get notification text
                                    text = elem.inner_text()
                                    
                                    # Skip if already processed
                                    msg_hash = self._message_hash('linkedin', text[:100])
                                    if msg_hash in self.processed_hashes:
                                        continue
                                    
                                    # Check for keywords
                                    text_lower = text.lower()
                                    if any(kw in text_lower for kw in self.keywords):
                                        notifications.append(LinkedInNotification(
                                            notification_type='linkedin_notification',
                                            from_user='LinkedIn',
                                            content=text[:500],
                                            timestamp=datetime.now()
                                        ))
                                        self.processed_hashes.add(msg_hash)
                                        self.logger.info(f'Found important notification')
                                except Exception as e:
                                    self.logger.debug(f'Error processing notification: {e}')
                                    continue
                                    
                        except Exception as e:
                            self.logger.debug(f'Could not open notifications: {e}')
                    
                except Exception as e:
                    self.logger.debug(f'No notifications button: {e}')
                
                # Check LinkedIn Messages
                try:
                    self.logger.info('Checking messages...')
                    
                    # Navigate to messages
                    page.goto('https://www.linkedin.com/messaging/', timeout=30000)
                    time.sleep(3)
                    
                    # Find unread conversations
                    try:
                        unread_chats = page.query_selector_all('[aria-label*="unread"]')[:5]
                        
                        for chat in unread_chats:
                            try:
                                # Get sender name
                                sender_elem = chat.query_selector('.message-conversation-card__sender-name')
                                sender = sender_elem.inner_text() if sender_elem else 'Unknown'
                                
                                # Get message snippet
                                snippet_elem = chat.query_selector('.message-conversation-card__message-snippet')
                                snippet = snippet_elem.inner_text() if snippet_elem else ''
                                
                                if not snippet:
                                    continue
                                
                                # Check for keywords
                                snippet_lower = snippet.lower()
                                if any(kw in snippet_lower for kw in self.keywords):
                                    msg_hash = self._message_hash(sender, snippet[:100])
                                    if msg_hash not in self.processed_hashes:
                                        notifications.append(LinkedInNotification(
                                            notification_type='linkedin_message',
                                            from_user=sender,
                                            content=snippet[:500],
                                            timestamp=datetime.now()
                                        ))
                                        self.processed_hashes.add(msg_hash)
                                        self.logger.info(f'Found important message from {sender}')
                                
                            except Exception as e:
                                self.logger.debug(f'Error processing chat: {e}')
                                continue
                                
                    except Exception as e:
                        self.logger.debug(f'No unread messages: {e}')
                        
                except Exception as e:
                    self.logger.debug(f'Could not access messages: {e}')
                
                browser.close()
                
                # Save state
                self._save_state()
                
        except Exception as e:
            self.logger.error(f'Error checking LinkedIn: {e}')
        
        return notifications
    
    def create_action_file(self, notification: LinkedInNotification) -> Optional[Path]:
        """Create markdown action file for LinkedIn notification."""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        safe_name = self.sanitize_filename(notification.from_user)[:30] if hasattr(self, 'sanitize_filename') else notification.from_user[:30].replace(' ', '_')
        filename = f'LINKEDIN_{timestamp}_{safe_name}.md'
        filepath = self.needs_action / filename
        
        # Determine priority
        content_lower = notification.content.lower()
        priority = 'high' if any(kw in content_lower for kw in ['urgent', 'asap', 'emergency']) else 'normal'
        
        # Find matched keywords
        matched_keywords = [kw for kw in self.keywords if kw in content_lower]
        
        content = f'''---
type: {notification.notification_type}
from: {notification.from_user}
received: {notification.timestamp.isoformat()}
priority: {priority}
status: pending
keywords: {', '.join(matched_keywords)}
---

# LinkedIn Notification Received

## Notification Details

- **Type:** {notification.notification_type.replace('_', ' ').title()}
- **From:** {notification.from_user}
- **Received:** {notification.timestamp.strftime('%Y-%m-%d %H:%M:%S')}
- **Priority:** {priority.title()}

## Content

{notification.content}

## Detected Keywords

{', '.join([f'- {kw}' for kw in matched_keywords])}

## Suggested Actions

- [ ] Review the notification/message
- [ ] Determine if response is needed
- [ ] Respond via LinkedIn (if required)
- [ ] Take necessary action (schedule meeting, send info, etc.)
- [ ] Mark this task as complete

## Notes

*Add any notes about processing this notification here.*

---

*Created by LinkedInWatcher at {self.get_timestamp() if hasattr(self, 'get_timestamp') else datetime.now().isoformat()}*

⚠️ **Note:** This notification was detected via LinkedIn Web automation.
Be aware of LinkedIn's terms of service when using automated tools.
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
        self.logger.info('Running single check cycle')
        items = self.check_for_updates()
        if items:
            self.logger.info(f'Found {len(items)} new notification(s)')
            for item in items:
                filepath = self.create_action_file(item)
                if filepath:
                    self.logger.info(f'Created action file: {filepath.name}')
        else:
            self.logger.info('No new important notifications')
    
    def run(self):
        """Main run loop."""
        self.logger.info(f'Starting {self.__class__.__name__}')
        self.logger.info(f'Vault path: {self.vault_path}')
        self.logger.info(f'Check interval: {self.check_interval}s')
        self.logger.info(f'Session: {self.session_path}')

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

                time.sleep(self.check_interval)

        except KeyboardInterrupt:
            self.logger.info(f'{self.__class__.__name__} stopped by user')
        except Exception as e:
            self.logger.error(f'Fatal error: {e}', exc_info=True)
            raise


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description='LinkedIn Watcher - Monitor LinkedIn for messages and notifications')
    parser.add_argument('vault_path', type=str, nargs='?', help='Path to the Obsidian vault root')
    parser.add_argument('--interval', '-i', type=int, default=300, help='Check interval in seconds (default: 300)')
    parser.add_argument('--login', action='store_true', help='Login to LinkedIn')
    parser.add_argument('--once', action='store_true', help='Run one check and exit')
    
    args = parser.parse_args()
    
    if not DOTENV_AVAILABLE:
        print("⚠️  Warning: python-dotenv not installed. Set LINKEDIN_EMAIL and LINKEDIN_PASSWORD manually.")
    
    if args.login:
        watcher = LinkedInWatcher(args.vault_path or '.')
        watcher.login()
        return
    
    if not args.vault_path:
        print("Error: vault_path required")
        print("\nUsage:")
        print("  python linkedin_watcher.py /path/to/vault")
        print("  python linkedin_watcher.py /path/to/vault --once")
        print("  python linkedin_watcher.py --login  # First time")
        sys.exit(1)
    
    watcher = LinkedInWatcher(args.vault_path, args.interval)
    
    if args.once:
        watcher.run_once()
    else:
        watcher.run()


if __name__ == '__main__':
    main()
