#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LinkedIn Poster - Automatically post updates to LinkedIn.

This skill uses Playwright to automate LinkedIn posting for business
promotion and lead generation. Includes human-in-the-loop approval.

Usage:
    python linkedin_poster.py --login
    python linkedin_poster.py --post "Your post content here"
    python linkedin_poster.py --post "Content" --vault /path/to/vault
    python linkedin_poster.py --list-pending
    python linkedin_poster.py --approve 1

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


class LinkedInPoster:
    """
    Automate LinkedIn posting with human-in-the-loop approval.
    """
    
    def __init__(self, vault_path: Optional[str] = None):
        if not PLAYWRIGHT_AVAILABLE:
            raise ImportError("Playwright not installed")
        
        self.vault_path = Path(vault_path) if vault_path else Path.cwd()
        self.session_path = self.vault_path / '.linkedin_session'
        self.session_path.mkdir(parents=True, exist_ok=True)
        
        # Credentials from environment
        self.email = os.getenv('LINKEDIN_EMAIL', '')
        self.password = os.getenv('LINKEDIN_PASSWORD', '')
        
        # Folders
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.approved = self.vault_path / 'Approved'
        self.done = self.vault_path / 'Done'
        
        for folder in [self.pending_approval, self.approved, self.done]:
            folder.mkdir(parents=True, exist_ok=True)
        
        # Setup logging
        self._setup_logging()
    
    def _setup_logging(self):
        """Configure logging."""
        log_dir = self.vault_path / 'Logs'
        log_dir.mkdir(parents=True, exist_ok=True)
        
        log_file = log_dir / f'linkedin_{datetime.now().strftime("%Y-%m-%d")}.log'
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger('LinkedInPoster')
    
    def login(self):
        """Login to LinkedIn and save session."""
        if not self.email or not self.password:
            self.logger.error('LinkedIn credentials not set in environment')
            self.logger.error('Set LINKEDIN_EMAIL and LINKEDIN_PASSWORD in .env file')
            print("\n⚠️  LinkedIn credentials required!")
            print("Create a .env file with:")
            print("  LINKEDIN_EMAIL=your@email.com")
            print("  LINKEDIN_PASSWORD=your_password")
            return False
        
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch_persistent_context(
                    self.session_path,
                    headless=False,  # Show browser for manual 2FA if needed
                    args=['--disable-blink-features=AutomationControlled']
                )
                
                page = browser.pages[0] if browser.pages else browser.new_page()
                
                self.logger.info('Navigating to LinkedIn login...')
                page.goto('https://www.linkedin.com/login', timeout=60000)
                
                # Wait for login form
                try:
                    page.wait_for_selector('#username', timeout=10000)
                    
                    # Enter credentials
                    self.logger.info('Entering credentials...')
                    page.fill('#username', self.email)
                    page.fill('#password', self.password)
                    
                    # Submit login
                    page.click('button[type="submit"]')
                    
                    # Wait for navigation
                    try:
                        page.wait_for_url('https://www.linkedin.com/feed/*', timeout=30000)
                        self.logger.info('✅ Login successful! Session saved.')
                        self.logger.info('You can close the browser now.')
                        
                        # Keep browser open briefly for user to verify
                        time.sleep(3)
                        browser.close()
                        
                        return True
                    except PlaywrightTimeout:
                        # May need manual 2FA
                        self.logger.info('Waiting for manual 2FA or verification...')
                        try:
                            page.wait_for_url('https://www.linkedin.com/feed/*', timeout=60000)
                            self.logger.info('✅ Login successful after verification!')
                            time.sleep(2)
                            browser.close()
                            return True
                        except PlaywrightTimeout:
                            self.logger.error('Login verification timed out')
                            browser.close()
                            return False
                    
                except PlaywrightTimeout:
                    self.logger.error('Login form not found. Manual login may be required.')
                    browser.close()
                    return False
                    
        except Exception as e:
            self.logger.error(f'Login error: {e}')
            return False
    
    def create_post(self, content: str, image_path: Optional[str] = None) -> bool:
        """
        Create a post on LinkedIn.
        
        Args:
            content: Post text content
            image_path: Optional path to image file
        """
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch_persistent_context(
                    self.session_path,
                    headless=False,  # Keep visible for debugging
                    args=['--disable-blink-features=AutomationControlled']
                )
                
                page = browser.pages[0] if browser.pages else browser.new_page()
                
                self.logger.info('Navigating to LinkedIn feed...')
                page.goto('https://www.linkedin.com/feed/', timeout=60000)
                
                # Wait for post creation box
                try:
                    page.wait_for_selector('[aria-label="Start a post"]', timeout=15000)
                    self.logger.info('Found post creation box')
                    
                    # Click to start post
                    page.click('[aria-label="Start a post"]')
                    
                    # Wait for post dialog
                    page.wait_for_selector('[contenteditable="true"]', timeout=10000)
                    
                    # Enter post content
                    self.logger.info('Entering post content...')
                    post_box = page.locator('[contenteditable="true"]').first
                    post_box.fill(content)
                    
                    # Add image if provided
                    if image_path:
                        self.logger.info(f'Adding image: {image_path}')
                        # Click photo/media icon
                        try:
                            page.click('[aria-label*="photo"], [aria-label*="image"], [aria-label*="media"]')
                            
                            # Upload file
                            file_input = page.locator('input[type="file"]')
                            file_input.set_input_files(image_path)
                            
                            # Wait for upload
                            time.sleep(3)
                            self.logger.info('Image uploaded')
                        except Exception as e:
                            self.logger.warning(f'Could not add image: {e}')
                    
                    # Click Post button
                    self.logger.info('Publishing post...')
                    try:
                        post_button = page.locator('button:has-text("Post"), button:has-text("Post")').first
                        post_button.click()
                        
                        # Wait for confirmation
                        time.sleep(3)
                        
                        # Check if post was published
                        if 'Your post was sent' in page.content() or 'feed' in page.url.lower():
                            self.logger.info('✅ Post published successfully!')
                            browser.close()
                            return True
                        else:
                            self.logger.warning('Post may not have been published')
                            browser.close()
                            return False
                            
                    except Exception as e:
                        self.logger.error(f'Could not click Post button: {e}')
                        browser.close()
                        return False
                        
                except PlaywrightTimeout as e:
                    self.logger.error(f'Timeout: {e}')
                    self.logger.error('LinkedIn may have changed their UI or detected automation')
                    browser.close()
                    return False
                    
        except Exception as e:
            self.logger.error(f'Post creation error: {e}')
            return False
    
    def create_approval_request(self, content: str, scheduled_time: Optional[str] = None) -> Optional[Path]:
        """
        Create an approval request file for a LinkedIn post.
        
        Args:
            content: Post content
            scheduled_time: Optional scheduled time ISO format
        
        Returns:
            Path to created approval file
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'LINKEDIN_POST_{timestamp}.md'
        filepath = self.pending_approval / filename
        
        content_md = f'''---
type: linkedin_post_request
action: linkedin_post
content: |
{chr(10).join(f'  {line}' for line in content.split(chr(10)))}
scheduled_time: {scheduled_time if scheduled_time else 'immediate'}
created: {self._get_timestamp()}
status: pending
---

# LinkedIn Post Approval Request

## Post Content

{content}

## Details

- **Created:** {self._get_timestamp()}
- **Scheduled:** {scheduled_time if scheduled_time else 'Immediate'}
- **Status:** Pending Approval

## To Approve

1. Review the post content above
2. Move this file to `/Approved` folder to publish

## To Reject

1. Add rejection reason below
2. Move this file to `/Rejected` folder

## Rejection Reason (if applicable)

*Add reason here if rejecting*

---

*Created by LinkedInPoster - Requires human approval before posting*
'''
        
        try:
            filepath.write_text(content_md)
            self.logger.info(f'✅ Created approval request: {filename}')
            return filepath
        except Exception as e:
            self.logger.error(f'Failed to create approval request: {e}')
            return None
    
    def process_approved_posts(self) -> int:
        """
        Process all approved posts in the Approved folder.
        
        Returns:
            Number of posts processed
        """
        approved_files = list(self.approved.glob('LINKEDIN_POST_*.md'))
        processed = 0
        
        for filepath in approved_files:
            try:
                content = filepath.read_text()
                
                # Extract post content from frontmatter
                post_content = self._extract_post_content(content)
                
                if post_content:
                    self.logger.info(f'Processing approved post from {filepath.name}')
                    
                    # Publish the post
                    success = self.create_post(post_content)
                    
                    if success:
                        # Move to Done
                        done_path = self.done / filepath.name
                        filepath.rename(done_path)
                        self.logger.info(f'✅ Post published and moved to Done')
                        processed += 1
                    else:
                        self.logger.error(f'❌ Failed to publish post')
                
            except Exception as e:
                self.logger.error(f'Error processing {filepath.name}: {e}')
        
        return processed
    
    def _extract_post_content(self, markdown_content: str) -> Optional[str]:
        """Extract post content from markdown file."""
        lines = markdown_content.split('\n')
        in_content = False
        content_lines = []
        
        for line in lines:
            if line.strip().startswith('content: |'):
                in_content = True
                continue
            
            if in_content:
                if line.startswith('  '):
                    content_lines.append(line[2:])  # Remove 2-space indent
                elif line.strip() and not line.startswith(' '):
                    break
        
        return '\n'.join(content_lines) if content_lines else None
    
    def list_pending_posts(self) -> List[Path]:
        """List all pending post approval requests."""
        return list(self.pending_approval.glob('LINKEDIN_POST_*.md'))
    
    def _get_timestamp(self) -> str:
        """Get current timestamp in ISO format."""
        return datetime.now().isoformat()
    
    def clear_session(self):
        """Clear saved LinkedIn session."""
        import shutil
        if self.session_path.exists():
            shutil.rmtree(self.session_path)
            self.logger.info(f'Session cleared: {self.session_path}')
            print("✅ LinkedIn session cleared")
        else:
            self.logger.info('No session to clear')


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description='LinkedIn Poster - Automate LinkedIn posts')
    parser.add_argument('--vault', type=str, help='Path to Obsidian vault')
    parser.add_argument('--post', type=str, help='Post content')
    parser.add_argument('--image', type=str, help='Path to image file')
    parser.add_argument('--schedule', type=str, help='Schedule post (ISO format)')
    parser.add_argument('--login', action='store_true', help='Login to LinkedIn')
    parser.add_argument('--list-pending', action='store_true', help='List pending posts')
    parser.add_argument('--approve', type=int, nargs='?', const=0, help='Approve and publish post')
    parser.add_argument('--logout', action='store_true', help='Clear session')
    
    args = parser.parse_args()
    
    if not DOTENV_AVAILABLE:
        print("⚠️  Warning: python-dotenv not installed. Set LINKEDIN_EMAIL and LINKEDIN_PASSWORD manually.")
    
    poster = LinkedInPoster(args.vault)
    
    if args.login:
        print("\n📝 LinkedIn Login")
        print("Opening browser for login...")
        poster.login()
        return
    
    if args.list_pending:
        pending = poster.list_pending_posts()
        if pending:
            print(f"\n📋 Pending LinkedIn Posts ({len(pending)}):")
            for i, post in enumerate(pending, 1):
                print(f"  {i}. {post.name}")
        else:
            print("✅ No pending posts")
        return
    
    if args.approve is not None:
        count = poster.process_approved_posts()
        print(f"\n✅ Processed {count} post(s)")
        return
    
    if args.logout:
        poster.clear_session()
        return
    
    if args.post:
        # Create approval request (HITL pattern)
        filepath = poster.create_approval_request(args.post, args.schedule)
        if filepath:
            print(f"\n✅ Created approval request: {filepath.name}")
            print("\n📋 Next Steps:")
            print("1. Review the file in Pending_Approval folder")
            print("2. Move to /Approved folder to publish")
            print("3. Run: python linkedin_poster.py --approve")
        else:
            print("❌ Failed to create approval request")
    else:
        parser.print_help()
        
        print("\n" + "="*50)
        print("📋 LinkedIn Poster - Quick Start")
        print("="*50)
        print("\n1. First time setup:")
        print("   python linkedin_poster.py --login")
        print("\n2. Create a post:")
        print("   python linkedin_poster.py --post \"Your post content\"")
        print("\n3. Approve and publish:")
        print("   python linkedin_poster.py --approve")


if __name__ == '__main__':
    main()
