#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LinkedIn Integration Module

Connects LinkedIn Poster, LinkedIn Watcher, and LinkedIn MCP server
with the AI Employee vault system.

Features:
- Unified LinkedIn API
- Automatic action file creation
- HITL approval workflow integration
- Engagement tracking

Usage:
    from linkedin_integration import LinkedInIntegration
    
    linkedin = LinkedInIntegration(vault_path)
    linkedin.process_messages()
    linkedin.create_post("Your post content")
"""

import json
import logging
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Any

# Add scripts directory to path
sys.path.insert(0, str(Path(__file__).parent))

try:
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    print("Playwright not installed. Install with: pip install playwright")

try:
    from dotenv import load_dotenv
    load_dotenv()
    DOTENV_AVAILABLE = True
except ImportError:
    DOTENV_AVAILABLE = False


class LinkedInIntegration:
    """
    Complete LinkedIn integration for AI Employee.
    
    Combines posting, messaging, and monitoring into unified interface.
    """
    
    def __init__(self, vault_path: str):
        self.vault_path = Path(vault_path)
        self.session_path = self.vault_path / '.linkedin_session'
        self.session_path.mkdir(parents=True, exist_ok=True)
        
        # Folders
        self.needs_action = self.vault_path / 'Needs_Action'
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.approved = self.vault_path / 'Approved'
        self.done = self.vault_path / 'Done'
        self.logs = self.vault_path / 'Logs'
        
        for folder in [self.needs_action, self.pending_approval, self.approved, self.done, self.logs]:
            folder.mkdir(parents=True, exist_ok=True)
        
        # Credentials
        self.email = os.getenv('LINKEDIN_EMAIL', '')
        self.password = os.getenv('LINKEDIN_PASSWORD', '')
        
        # Keywords for filtering
        self.keywords = ['urgent', 'asap', 'opportunity', 'job', 'hiring', 'project', 'freelance', 'interested']
        
        # Setup logging
        self._setup_logging()
        
        # Track processed items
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
        self.logger = logging.getLogger('LinkedInIntegration')
    
    def _load_state(self):
        """Load state from disk."""
        state_file = self.vault_path / '.linkedin_state.json'
        if state_file.exists():
            try:
                state = json.loads(state_file.read_text())
                self.processed_hashes = set(state.get('processed_hashes', []))
                self.logger.info(f'Loaded state: {len(self.processed_hashes)} processed items')
            except Exception as e:
                self.logger.warning(f'Could not load state: {e}')
    
    def _save_state(self):
        """Save state to disk."""
        state_file = self.vault_path / '.linkedin_state.json'
        try:
            state = {'processed_hashes': list(self.processed_hashes)}
            if len(state['processed_hashes']) > 500:
                state['processed_hashes'] = state['processed_hashes'][-500:]
            state_file.write_text(json.dumps(state, indent=2))
        except Exception as e:
            self.logger.warning(f'Could not save state: {e}')
    
    def _message_hash(self, from_user: str, content: str) -> str:
        """Create unique hash for deduplication."""
        import hashlib
        return hashlib.md5(f"{from_user}:{content}".encode()).hexdigest()
    
    def login(self) -> bool:
        """Login to LinkedIn."""
        if not self.email or not self.password:
            self.logger.error('LinkedIn credentials not set')
            return False
        
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch_persistent_context(
                    self.session_path,
                    headless=False,
                    args=['--disable-blink-features=AutomationControlled']
                )
                
                page = browser.pages[0] if browser.pages else browser.new_page()
                page.goto('https://www.linkedin.com/login', timeout=60000)
                
                page.wait_for_selector('#username', timeout=10000)
                page.fill('#username', self.email)
                page.fill('#password', self.password)
                page.click('button[type="submit"]')
                
                try:
                    page.wait_for_url('https://www.linkedin.com/feed/*', timeout=60000)
                    self.logger.info('SUCCESS: LinkedIn login successful')
                    time.sleep(2)
                    browser.close()
                    return True
                except PlaywrightTimeout:
                    self.logger.info('Waiting for manual 2FA...')
                    try:
                        page.wait_for_url('https://www.linkedin.com/feed/*', timeout=60000)
                        self.logger.info('SUCCESS: Login after 2FA')
                        time.sleep(2)
                        browser.close()
                        return True
                    except:
                        return False
                        
        except Exception as e:
            self.logger.error(f'Login error: {e}')
            return False
    
    def create_post(self, content: str, image_path: Optional[str] = None, 
                   require_approval: bool = True) -> Dict:
        """
        Create a LinkedIn post.
        
        Args:
            content: Post text content
            image_path: Optional path to image
            require_approval: If True, create approval request (HITL)
        """
        if require_approval:
            # Create approval request
            return self._create_approval_request('post', content, image_path)
        else:
            # Post directly
            return self._post_to_linkedin(content, image_path)
    
    def _create_approval_request(self, action_type: str, content: str, 
                                image_path: Optional[str] = None) -> Dict:
        """Create approval request file for HITL workflow."""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'LINKEDIN_{action_type.upper()}_{timestamp}.md'
        filepath = self.pending_approval / filename
        
        content_md = f'''---
type: linkedin_{action_type}_request
action: linkedin_{action_type}
content: |
{chr(10).join(f'  {line}' for line in content.split(chr(10)))}
image_path: {image_path if image_path else 'none'}
created: {datetime.now().isoformat()}
status: pending
---

# LinkedIn {action_type.title()} Approval Request

## Content

{content}

{"## Image Attachment\n\nImage: " + image_path if image_path else ""}

## To Approve

1. Review the content above
2. Move this file to `/Approved` folder

## To Reject

1. Add rejection reason below  
2. Move this file to `/Rejected` folder

## Rejection Reason (if applicable)

*Add reason here if rejecting*

---

*Created by LinkedIn Integration - Requires human approval*
'''
        
        try:
            filepath.write_text(content_md)
            self.logger.info(f'Created approval request: {filename}')
            return {'success': True, 'filepath': str(filepath), 'status': 'pending_approval'}
        except Exception as e:
            self.logger.error(f'Failed to create approval request: {e}')
            return {'success': False, 'error': str(e)}
    
    def _post_to_linkedin(self, content: str, image_path: Optional[str] = None) -> Dict:
        """Actually post to LinkedIn."""
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch_persistent_context(
                    self.session_path,
                    headless=True,
                    args=['--disable-blink-features=AutomationControlled']
                )
                
                page = browser.pages[0] if browser.pages else browser.new_page()
                page.goto('https://www.linkedin.com/feed/', timeout=60000)
                
                # Wait for post box
                page.wait_for_selector('[aria-label="Start a post"]', timeout=15000)
                page.click('[aria-label="Start a post"]')
                
                # Wait for dialog
                page.wait_for_selector('[contenteditable="true"]', timeout=10000)
                
                # Enter content
                post_box = page.locator('[contenteditable="true"]').first
                post_box.fill(content)
                
                # Add image if provided
                if image_path:
                    page.click('[aria-label*="photo"], [aria-label*="image"]')
                    file_input = page.locator('input[type="file"]')
                    file_input.set_input_files(image_path)
                    page.wait_for_timeout(3000)
                
                # Click Post
                page.click('button:has-text("Post")')
                page.wait_for_timeout(3000)
                
                self.logger.info('SUCCESS: Post published to LinkedIn')
                browser.close()
                
                return {'success': True, 'message': 'Post published successfully'}
                
        except Exception as e:
            self.logger.error(f'Post error: {e}')
            return {'success': False, 'error': str(e)}
    
    def process_approved_posts(self) -> int:
        """Process all approved posts."""
        approved_files = list(self.approved.glob('LINKEDIN_POST_*.md'))
        processed = 0
        
        for filepath in approved_files:
            content = filepath.read_text()
            
            # Extract post content
            post_content = self._extract_content(content)
            
            if post_content:
                self.logger.info(f'Processing approved post from {filepath.name}')
                result = self._post_to_linkedin(post_content)
                
                if result['success']:
                    # Move to Done
                    done_path = self.done / filepath.name
                    filepath.rename(done_path)
                    self.logger.info(f'Post published and moved to Done')
                    processed += 1
        
        return processed
    
    def _extract_content(self, markdown_content: str) -> Optional[str]:
        """Extract content from markdown file."""
        lines = markdown_content.split('\n')
        in_content = False
        content_lines = []
        
        for line in lines:
            if line.strip().startswith('content: |'):
                in_content = True
                continue
            if in_content:
                if line.startswith('  '):
                    content_lines.append(line[2:])
                elif line.strip() and not line.startswith(' '):
                    break
        
        return '\n'.join(content_lines) if content_lines else None
    
    def check_messages(self) -> List[Dict]:
        """Check LinkedIn for new messages."""
        messages = []
        
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch_persistent_context(
                    self.session_path,
                    headless=True,
                    args=['--disable-blink-features=AutomationControlled']
                )
                
                page = browser.pages[0] if browser.pages else browser.new_page()
                page.goto('https://www.linkedin.com/messaging/', timeout=60000)
                page.wait_for_timeout(5000)
                
                # Find unread conversations
                try:
                    unread_chats = page.query_selector_all('[aria-label*="unread"]')[:5]
                    
                    for chat in unread_chats:
                        try:
                            sender_elem = chat.query_selector('.message-conversation-card__sender-name')
                            snippet_elem = chat.query_selector('.message-conversation-card__message-snippet')
                            
                            sender = sender_elem.inner_text() if sender_elem else 'Unknown'
                            snippet = snippet_elem.inner_text() if snippet_elem else ''
                            
                            if not snippet:
                                continue
                            
                            # Check for keywords
                            snippet_lower = snippet.lower()
                            if any(kw in snippet_lower for kw in self.keywords):
                                msg_hash = self._message_hash(sender, snippet[:100])
                                if msg_hash not in self.processed_hashes:
                                    messages.append({
                                        'from': sender,
                                        'content': snippet[:500],
                                        'timestamp': datetime.now().isoformat()
                                    })
                                    self.processed_hashes.add(msg_hash)
                                    self.logger.info(f'Found important message from {sender}')
                            
                        except Exception as e:
                            self.logger.debug(f'Error processing chat: {e}')
                            continue
                            
                except Exception as e:
                    self.logger.debug(f'No unread messages: {e}')
                
                browser.close()
                self._save_state()
                
        except Exception as e:
            self.logger.error(f'Error checking messages: {e}')
        
        return messages
    
    def process_messages(self) -> int:
        """Process LinkedIn messages and create action files."""
        messages = self.check_messages()
        created = 0
        
        for msg in messages:
            filepath = self._create_message_action_file(msg)
            if filepath:
                created += 1
        
        return created
    
    def _create_message_action_file(self, message: Dict) -> Optional[Path]:
        """Create action file for LinkedIn message."""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        safe_name = message['from'][:30].replace(' ', '_')
        filename = f'LINKEDIN_MSG_{timestamp}_{safe_name}.md'
        filepath = self.needs_action / filename
        
        # Find matched keywords
        matched_keywords = [kw for kw in self.keywords if kw in message['content'].lower()]
        
        content = f'''---
type: linkedin_message
from: {message['from']}
received: {message['timestamp']}
priority: high
status: pending
keywords: {', '.join(matched_keywords)}
---

# LinkedIn Message Received

## Message Details

- **From:** {message['from']}
- **Received:** {datetime.fromisoformat(message['timestamp']).strftime('%Y-%m-%d %H:%M:%S')}
- **Priority:** High

## Content

{message['content']}

## Detected Keywords

{', '.join([f'- {kw}' for kw in matched_keywords])}

## Suggested Actions

- [ ] Read and understand the message
- [ ] Determine if response is needed
- [ ] Draft response via LinkedIn
- [ ] Schedule call/meeting if needed
- [ ] Mark this task as complete

## Notes

*Add any notes about processing this message here.*

---

*Created by LinkedIn Integration at {datetime.now().isoformat()}*
'''
        
        try:
            filepath.write_text(content)
            self.logger.info(f'Created action file: {filepath.name}')
            return filepath
        except Exception as e:
            self.logger.error(f'Failed to create action file: {e}')
            return None
    
    def get_engagement_stats(self) -> Dict:
        """Get LinkedIn engagement statistics."""
        # This would require more advanced scraping
        # For now, return basic stats from action files
        
        posts_created = len(list(self.done.glob('LINKEDIN_POST_*.md')))
        messages_processed = len(list(self.done.glob('LINKEDIN_MSG_*.md')))
        pending_approval = len(list(self.pending_approval.glob('LINKEDIN_*.md')))
        
        return {
            'posts_created': posts_created,
            'messages_processed': messages_processed,
            'pending_approval': pending_approval,
            'last_updated': datetime.now().isoformat()
        }


def main():
    """Main entry point for testing."""
    import argparse
    
    parser = argparse.ArgumentParser(description='LinkedIn Integration')
    parser.add_argument('vault_path', help='Path to Obsidian vault')
    parser.add_argument('--login', action='store_true', help='Login to LinkedIn')
    parser.add_argument('--check-messages', action='store_true', help='Check messages')
    parser.add_argument('--process-posts', action='store_true', help='Process approved posts')
    parser.add_argument('--stats', action='store_true', help='Show engagement stats')
    
    args = parser.parse_args()
    
    linkedin = LinkedInIntegration(args.vault_path)
    
    if args.login:
        print("Logging in to LinkedIn...")
        linkedin.login()
    
    if args.check_messages:
        print("Checking messages...")
        count = linkedin.process_messages()
        print(f"Processed {count} message(s)")
    
    if args.process_posts:
        print("Processing approved posts...")
        count = linkedin.process_approved_posts()
        print(f"Published {count} post(s)")
    
    if args.stats:
        print("LinkedIn Engagement Stats:")
        stats = linkedin.get_engagement_stats()
        for key, value in stats.items():
            print(f"  {key}: {value}")


if __name__ == '__main__':
    main()
