#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WhatsApp Watcher - Monitors WhatsApp Web for new messages.

This watcher uses Playwright to automate WhatsApp Web and check for
unread messages containing important keywords.

Usage:
    python whatsapp_watcher.py /path/to/vault
    python whatsapp_watcher.py /path/to/vault --interval 60
    python whatsapp_watcher.py /path/to/vault --once

⚠️ WARNING: Be aware of WhatsApp's terms of service when using automation.
"""

import argparse
import json
import logging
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

# Add parent directory to path for base_watcher
sys.path.insert(0, str(Path(__file__).parent.parent.parent / 'scripts'))
from base_watcher import BaseWatcher


class WhatsAppMessage:
    """Represents a WhatsApp message."""
    
    def __init__(self, contact: str, phone: str, text: str, timestamp: datetime):
        self.contact = contact
        self.phone = phone
        self.text = text
        self.timestamp = timestamp
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'contact': self.contact,
            'phone': self.phone,
            'text': self.text,
            'timestamp': self.timestamp.isoformat()
        }


class WhatsAppWatcher(BaseWatcher):
    """
    Watcher that monitors WhatsApp Web for new messages.
    """
    
    def __init__(self, vault_path: str, check_interval: int = 30):
        if not PLAYWRIGHT_AVAILABLE:
            raise ImportError(
                "Playwright not installed. "
                "Install with: pip install playwright && playwright install chromium"
            )
        
        super().__init__(vault_path, check_interval)
        self.session_path = self.vault_path / '.whatsapp_session'
        self.session_path.mkdir(parents=True, exist_ok=True)
        
        # Keywords to filter important messages
        self.keywords = ['urgent', 'asap', 'invoice', 'payment', 'help', 'important', 'pricing']
        
        # Track processed messages to avoid duplicates
        self.processed_hashes: set = set()
        self._load_state()
    
    def _load_state(self):
        """Load state from disk."""
        state_file = self.vault_path / '.whatsapp_watcher_state.json'
        if state_file.exists():
            try:
                state = json.loads(state_file.read_text())
                self.processed_hashes = set(state.get('processed_hashes', []))
                self.logger.info(f'Loaded state: {len(self.processed_hashes)} previously processed messages')
            except Exception as e:
                self.logger.warning(f'Could not load state: {e}')
    
    def _save_state(self):
        """Save state to disk."""
        state_file = self.vault_path / '.whatsapp_watcher_state.json'
        try:
            state = {'processed_hashes': list(self.processed_hashes)}
            # Keep only last 500 hashes to prevent unbounded growth
            if len(state['processed_hashes']) > 500:
                state['processed_hashes'] = state['processed_hashes'][-500:]
            state_file.write_text(json.dumps(state, indent=2))
        except Exception as e:
            self.logger.warning(f'Could not save state: {e}')
    
    def _message_hash(self, contact: str, text: str, timestamp: str) -> str:
        """Create unique hash for message deduplication."""
        import hashlib
        content = f"{contact}:{text}:{timestamp}"
        return hashlib.md5(content.encode()).hexdigest()
    
    def check_for_updates(self) -> List[WhatsAppMessage]:
        """Check WhatsApp Web for new messages."""
        messages = []
        
        try:
            with sync_playwright() as p:
                # Launch browser with persistent context
                browser = p.chromium.launch_persistent_context(
                    self.session_path,
                    headless=True,
                    args=[
                        '--disable-blink-features=AutomationControlled',
                        '--no-sandbox'
                    ]
                )
                
                page = browser.pages[0] if browser.pages else browser.new_page()
                
                self.logger.info('Navigating to WhatsApp Web...')
                page.goto('https://web.whatsapp.com', timeout=60000)
                
                # Wait for chat list to load (or QR code if not logged in)
                try:
                    page.wait_for_selector('[data-testid="chat-list"]', timeout=30000)
                    self.logger.info('WhatsApp Web loaded successfully')
                except PlaywrightTimeout:
                    self.logger.warning('WhatsApp Web not loaded. Please scan QR code if prompted.')
                    # Wait additional time for manual QR scan
                    try:
                        page.wait_for_selector('[data-testid="chat-list"]', timeout=60000)
                    except PlaywrightTimeout:
                        self.logger.error('Failed to load WhatsApp Web after QR scan timeout')
                        browser.close()
                        return messages
                
                # Small delay for content to fully load
                time.sleep(3)
                
                # Find unread messages
                self.logger.info('Scanning for unread messages...')
                
                # Look for chat entries with unread indicators
                try:
                    unread_chats = page.query_selector_all('[aria-label*="unread"]')
                    self.logger.info(f'Found {len(unread_chats)} potentially unread chats')
                    
                    for chat in unread_chats:
                        try:
                            # Extract contact name
                            contact_elem = chat.query_selector('[data-testid="chat-info"]')
                            contact = contact_elem.inner_text() if contact_elem else 'Unknown'
                            
                            # Extract message text
                            message_elem = chat.query_selector('[data-testid="conversation-snippet"]')
                            text = message_elem.inner_text() if message_elem else ''
                            
                            # Skip if no text or doesn't contain keywords
                            text_lower = text.lower()
                            if not any(kw in text_lower for kw in self.keywords):
                                continue
                            
                            # Create unique hash
                            msg_hash = self._message_hash(contact, text, datetime.now().isoformat())
                            
                            if msg_hash not in self.processed_hashes:
                                messages.append(WhatsAppMessage(
                                    contact=contact,
                                    phone='Unknown',  # WhatsApp Web doesn't easily expose phone numbers
                                    text=text,
                                    timestamp=datetime.now()
                                ))
                                self.processed_hashes.add(msg_hash)
                                self.logger.info(f'Found important message from {contact}')
                        
                        except Exception as e:
                            self.logger.debug(f'Error processing chat: {e}')
                            continue
                
                except Exception as e:
                    self.logger.error(f'Error scanning messages: {e}')
                
                # Close browser
                browser.close()
                
                # Save state
                self._save_state()
                
        except Exception as e:
            self.logger.error(f'Error in WhatsApp watcher: {e}')
        
        return messages
    
    def create_action_file(self, message: WhatsAppMessage) -> Optional[Path]:
        """Create markdown action file for WhatsApp message."""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        safe_name = self.sanitize_filename(message.contact)[:30]
        filename = f'WHATSAPP_{timestamp}_{safe_name}.md'
        filepath = self.needs_action / filename
        
        # Determine priority based on keywords
        text_lower = message.text.lower()
        priority = 'high' if any(kw in text_lower for kw in ['urgent', 'asap', 'emergency']) else 'normal'
        
        # Find matched keywords
        matched_keywords = [kw for kw in self.keywords if kw in text_lower]
        
        content = f'''---
type: whatsapp
from: {message.contact}
phone: {message.phone}
received: {message.timestamp.isoformat()}
priority: {priority}
status: pending
keywords: {', '.join(matched_keywords)}
---

# WhatsApp Message Received

## Contact Information

- **Name:** {message.contact}
- **Phone:** {message.phone}
- **Received:** {message.timestamp.strftime('%Y-%m-%d %H:%M:%S')}

## Message Content

{message.text}

## Detected Keywords

{', '.join([f'- {kw}' for kw in matched_keywords])}

## Suggested Actions

- [ ] Read and understand the message
- [ ] Determine if reply is needed
- [ ] Reply via WhatsApp (if required)
- [ ] Take necessary action (create invoice, provide info, etc.)
- [ ] Mark this task as complete

## Notes

*Add any notes about processing this message here.*

---

*Created by WhatsAppWatcher at {self.get_timestamp()}*

⚠️ **Note:** This message was detected via WhatsApp Web automation.
Be aware of WhatsApp's terms of service when using automated tools.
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
            self.logger.info('No new important messages')
    
    def clear_session(self):
        """Clear saved WhatsApp session."""
        import shutil
        if self.session_path.exists():
            shutil.rmtree(self.session_path)
            self.logger.info(f'Session cleared: {self.session_path}')
        else:
            self.logger.info('No session to clear')


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description='WhatsApp Watcher - Monitor WhatsApp Web for messages')
    parser.add_argument('vault_path', type=str, nargs='?', help='Path to the Obsidian vault root')
    parser.add_argument('--interval', '-i', type=int, default=30, help='Check interval in seconds (default: 30)')
    parser.add_argument('--once', action='store_true', help='Run one check and exit')
    parser.add_argument('--logout', action='store_true', help='Clear saved session and exit')
    parser.add_argument('--session', type=str, help='Custom session path')
    
    args = parser.parse_args()
    
    if not args.vault_path:
        print("Error: vault_path required")
        sys.exit(1)
    
    watcher = WhatsAppWatcher(args.vault_path, args.interval)
    
    if args.session:
        watcher.session_path = Path(args.session)
    
    if args.logout:
        watcher.clear_session()
        return
    
    if args.once:
        watcher.run_once()
    else:
        watcher.run()


if __name__ == '__main__':
    main()
