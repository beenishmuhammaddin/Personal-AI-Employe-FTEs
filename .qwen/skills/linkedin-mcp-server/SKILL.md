---
name: linkedin-mcp-server
description: |
  Model Context Protocol (MCP) server for LinkedIn integration.
  Provides tools for posting updates, reading messages, sending connection requests,
  and monitoring engagement. Integrates with AI Employee for automated
  LinkedIn workflows with human-in-the-loop approval.
  
  ⚠️ WARNING: LinkedIn may detect and restrict automated access.
  Use responsibly and consider LinkedIn API for production.
---

# LinkedIn MCP Server

MCP server for LinkedIn automation via browser automation.

## Prerequisites

1. **Playwright Installed**
   ```bash
   pip install playwright
   playwright install chromium
   ```

2. **LinkedIn Credentials**
   - Email/Phone
   - Password
   - Session will be saved

3. **Environment Variables**
   Create `.env` file:
   ```bash
   LINKEDIN_EMAIL=your@email.com
   LINKEDIN_PASSWORD=your_password
   VAULT_PATH=/path/to/AI_Employee_Vault
   ```

## Usage

### Start LinkedIn MCP Server

```bash
# Start the server
node linkedin-mcp-server.js

# Or use Python version
python linkedin_mcp_server.py
```

### Configure in Claude Code

Add to `~/.config/claude-code/mcp.json`:

```json
{
  "servers": [
    {
      "name": "linkedin",
      "command": "python",
      "args": ["/path/to/linkedin_mcp_server.py"],
      "env": {
        "LINKEDIN_EMAIL": "your@email.com",
        "LINKEDIN_PASSWORD": "your_password"
      }
    }
  ]
}
```

## Available Tools

### `create_post`

Create a post on LinkedIn.

**Parameters:**
- `content` (string, required): Post text content
- `image_path` (string, optional): Path to image file
- `schedule_time` (string, optional): Schedule time (ISO format)

**Example:**
```json
{
  "content": "🚀 Excited to announce our new AI Employee service! #AI #Automation",
  "image_path": "/path/to/image.png"
}
```

### `send_message`

Send a message to a LinkedIn connection.

**Parameters:**
- `recipient_name` (string, required): Name of recipient
- `message` (string, required): Message content
- `connection_degree` (string, optional): 1st, 2nd, or 3rd

**Example:**
```json
{
  "recipient_name": "John Smith",
  "message": "Hi John, I saw your post about AI automation. Would love to connect!"
}
```

### `get_messages`

Get recent LinkedIn messages.

**Parameters:**
- `limit` (number, optional): Maximum messages to return (default: 10)
- `unread_only` (boolean, optional): Only unread messages

**Example:**
```json
{
  "limit": 5,
  "unread_only": true
}
```

### `send_connection_request`

Send a connection request with note.

**Parameters:**
- `profile_name` (string, required): Name of profile
- `profile_url` (string, optional): LinkedIn profile URL
- `note` (string, optional): Connection note (max 300 chars)

**Example:**
```json
{
  "profile_name": "Jane Doe",
  "profile_url": "https://linkedin.com/in/janedoe",
  "note": "Hi Jane, I'd like to connect and learn more about your work in AI."
}
```

### `get_notifications`

Get recent LinkedIn notifications.

**Parameters:**
- `limit` (number, optional): Maximum notifications (default: 10)
- `type` (string, optional): Filter by type (likes, comments, connections)

**Example:**
```json
{
  "limit": 10,
  "type": "all"
}
```

### `get_profile_views`

Get profile view statistics.

**Parameters:**
- `period` (string, optional): Time period (week, month, all-time)

**Example:**
```json
{
  "period": "week"
}
```

## Integration with AI Employee

### Workflow: LinkedIn Lead Capture

```
1. LinkedIn Watcher detects message with keyword
   ↓
2. Creates action file in Needs_Action/
   ↓
3. Orchestrator processes with Qwen Code
   ↓
4. LinkedIn MCP drafts response
   ↓
5. Human reviews (HITL approval)
   ↓
6. LinkedIn MCP sends message
   ↓
7. Task moved to Done/
```

### Example: Respond to Lead

```javascript
// MCP call from AI Employee
await mcp.callTool('send_message', {
  recipient_name: 'John Smith',
  message: `Hi John,

Thanks for your interest in our AI Employee service!

I'd be happy to schedule a demo call. What time works best for you this week?

Best regards,
AI Employee Team`
});
```

## Implementation (Python)

```python
#!/usr/bin/env python3
"""
LinkedIn MCP Server

Provides LinkedIn automation via Playwright browser automation.
"""

import json
import os
import sys
from pathlib import Path
from datetime import datetime

try:
    from playwright.sync_api import sync_playwright
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    print("Playwright not installed")

from mcp.server import Server


class LinkedInMCP:
    """LinkedIn MCP Server implementation."""
    
    def __init__(self):
        self.email = os.getenv('LINKEDIN_EMAIL', '')
        self.password = os.getenv('LINKEDIN_PASSWORD', '')
        self.session_path = Path.cwd() / '.linkedin_session'
        self.session_path.mkdir(parents=True, exist_ok=True)
        
        if not PLAYWRIGHT_AVAILABLE:
            raise ImportError("Playwright not installed")
    
    def _get_browser(self):
        """Get browser instance with persistent context."""
        from playwright.sync_api import sync_playwright
        
        p = sync_playwright().start()
        browser = p.chromium.launch_persistent_context(
            self.session_path,
            headless=True,
            args=['--disable-blink-features=AutomationControlled']
        )
        return browser
    
    def _ensure_logged_in(self, browser):
        """Ensure logged into LinkedIn."""
        page = browser.pages[0] if browser.pages else browser.new_page()
        
        # Check if already logged in
        page.goto('https://www.linkedin.com/feed/', timeout=30000)
        
        try:
            page.wait_for_selector('[data-control-name="feed_updates"]', timeout=5000)
            return page  # Already logged in
        except:
            # Need to login
            page.goto('https://www.linkedin.com/login', timeout=30000)
            page.fill('#username', self.email)
            page.fill('#password', self.password)
            page.click('button[type="submit"]')
            page.wait_for_url('https://www.linkedin.com/feed/*', timeout=60000)
            return page
    
    def create_post(self, content: str, image_path: str = None) -> dict:
        """Create a LinkedIn post."""
        browser = None
        try:
            browser = self._get_browser()
            page = self._ensure_logged_in(browser)
            
            # Navigate to feed
            page.goto('https://www.linkedin.com/feed/', timeout=30000)
            
            # Click start post
            page.click('[aria-label="Start a post"]')
            
            # Wait for post dialog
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
            
            return {
                'success': True,
                'message': 'Post created successfully',
                'content': content[:100]
            }
            
        except Exception as e:
            return {
                'success': False,
                'message': f'Error creating post: {str(e)}'
            }
        finally:
            if browser:
                browser.close()
    
    def send_message(self, recipient_name: str, message: str) -> dict:
        """Send a LinkedIn message."""
        browser = None
        try:
            browser = self._get_browser()
            page = self._ensure_logged_in(browser)
            
            # Navigate to messaging
            page.goto('https://www.linkedin.com/messaging/', timeout=30000)
            page.wait_for_timeout(3000)
            
            # Search for recipient
            search_box = page.locator('[aria-label="Search messages"]')
            search_box.fill(recipient_name)
            page.wait_for_timeout(2000)
            
            # Click on first result
            results = page.query_selector_all('.message-conversation-card')
            if not results:
                return {
                    'success': False,
                    'message': f'Could not find {recipient_name}'
                }
            
            results[0].click()
            page.wait_for_timeout(2000)
            
            # Type and send message
            message_box = page.locator('[contenteditable="true"][aria-label="Type a message"]')
            message_box.fill(message)
            page.keyboard.press('Enter')
            page.wait_for_timeout(2000)
            
            return {
                'success': True,
                'message': f'Message sent to {recipient_name}',
                'recipient': recipient_name
            }
            
        except Exception as e:
            return {
                'success': False,
                'message': f'Error sending message: {str(e)}'
            }
        finally:
            if browser:
                browser.close()
    
    def get_messages(self, limit: int = 10, unread_only: bool = False) -> dict:
        """Get recent LinkedIn messages."""
        browser = None
        try:
            browser = self._get_browser()
            page = self._ensure_logged_in(browser)
            
            page.goto('https://www.linkedin.com/messaging/', timeout=30000)
            page.wait_for_timeout(3000)
            
            # Get conversations
            conversations = page.query_selector_all('.message-conversation-card')[:limit]
            
            messages = []
            for conv in conversations:
                try:
                    sender = conv.query_selector('.message-conversation-card__sender-name')
                    snippet = conv.query_selector('.message-conversation-card__message-snippet')
                    
                    if sender and snippet:
                        messages.append({
                            'sender': sender.inner_text(),
                            'snippet': snippet.inner_text(),
                            'timestamp': datetime.now().isoformat()
                        })
                except:
                    continue
            
            return {
                'success': True,
                'messages': messages,
                'count': len(messages)
            }
            
        except Exception as e:
            return {
                'success': False,
                'message': f'Error getting messages: {str(e)}'
            }
        finally:
            if browser:
                browser.close()


# Create MCP server
server = Server('linkedin-mcp')
linkedin = LinkedInMCP()


@server.tool('create_post')
def create_post_tool(content: str, image_path: str = None) -> dict:
    """Create a post on LinkedIn."""
    return linkedin.create_post(content, image_path)


@server.tool('send_message')
def send_message_tool(recipient_name: str, message: str) -> dict:
    """Send a message to a LinkedIn connection."""
    return linkedin.send_message(recipient_name, message)


@server.tool('get_messages')
def get_messages_tool(limit: int = 10, unread_only: bool = False) -> dict:
    """Get recent LinkedIn messages."""
    return linkedin.get_messages(limit, unread_only)


if __name__ == '__main__':
    # Run server
    server.run()
```

## Error Handling

| Error | Cause | Solution |
|-------|-------|----------|
| `Login failed` | Wrong credentials | Check email/password |
| `Session expired` | Cookie expired | Re-login with credentials |
| `Rate limited` | Too many actions | Wait 24 hours |
| `Element not found` | LinkedIn UI changed | Update selectors |

## Best Practices

1. **Use HITL Approval** - Always approve posts/messages before sending
2. **Rate Limit** - Max 10-20 actions per day
3. **Human-Like Timing** - Add random delays between actions
4. **Monitor Session** - Re-authenticate if session expires
5. **Log Everything** - Keep audit trail of all actions

---

*Part of AI Employee Gold Tier - LinkedIn Full Integration*
