---
name: whatsapp-watcher
description: |
  Monitor WhatsApp Web for new messages containing important keywords.
  Uses Playwright browser automation to detect unread messages and create
  action files in Obsidian vault for AI Employee processing.
  
  ⚠️ WARNING: Be aware of WhatsApp's terms of service when using automation.
  Use at your own risk and consider using WhatsApp Business API for production.
---

# WhatsApp Watcher Skill

Monitor WhatsApp Web and create action files for important messages.

## ⚠️ Important Notice

This skill uses WhatsApp Web automation. Be aware:
- **Terms of Service**: Automated access may violate WhatsApp's ToS
- **Rate Limiting**: Don't poll too frequently (minimum 30 seconds)
- **Session Management**: Keep browser session persistent
- **Production Use**: Consider WhatsApp Business API instead

## Prerequisites

1. **Install Playwright**
   ```bash
   pip install playwright
   playwright install chromium
   ```

2. **WhatsApp Web Account**
   - Have WhatsApp Web QR code ready for scanning
   - Session will be saved for reuse

## Usage

### Run WhatsApp Watcher

```bash
# Continuous monitoring (checks every 30 seconds)
python whatsapp_watcher.py /path/to/AI_Employee_Vault

# Custom check interval (minimum 30 seconds recommended)
python whatsapp_watcher.py /path/to/AI_Employee_Vault --interval 60

# One-time check (for testing)
python whatsapp_watcher.py /path/to/AI_Employee_Vault --once

# With custom session path
python whatsapp_watcher.py /path/to/AI_Employee_Vault --session /path/to/session
```

### First Time Setup

1. Run the watcher
2. Browser will open to WhatsApp Web
3. Scan QR code with your phone
4. Session is saved for future use
5. Browser closes automatically

## Configuration

### Environment Variables

Create `.env` file:

```bash
VAULT_PATH=/path/to/AI_Employee_Vault
WHATSAPP_SESSION_PATH=~/.whatsapp_session
CHECK_INTERVAL=30
WATCHDOG_KEYWORDS=urgent,asap,invoice,payment,help
```

### Keyword Filtering

Default keywords that trigger action file creation:

```python
keywords = ['urgent', 'asap', 'invoice', 'payment', 'help', 'important', 'pricing']
```

Edit `whatsapp_watcher.py` to customize.

## Action File Format

Created files follow this schema:

```markdown
---
type: whatsapp
from: +1-555-0123
contact_name: John Smith
received: 2026-03-03T10:30:00
priority: high
status: pending
message_text: Urgent: Need invoice for January project
---

# WhatsApp Message Received

## Contact Information

- **Name:** John Smith
- **Phone:** +1-555-0123
- **Received:** 2026-03-03 10:30:00

## Message Content

Urgent: Need invoice for January project

## Detected Keywords

- urgent
- invoice

## Suggested Actions

- [ ] Read and understand the message
- [ ] Determine if reply is needed
- [ ] Reply via WhatsApp (if required)
- [ ] Take necessary action (create invoice, etc.)
- [ ] Mark this task as complete

## Notes

*Add any notes about processing this message here.*
```

## Integration with AI Employee

```
AI_Employee_Vault/
├── Needs_Action/
│   └── WHATSAPP_20260303_103000_John_Smith.md  ← Created by WhatsApp Watcher
├── Plans/
│   └── PLAN_reply_whatsapp_...md               ← Created by Orchestrator
└── Done/
    └── WHATSAPP_...md                          ← Moved when complete
```

## How It Works

1. **Browser Launch**: Opens Chromium with persistent session
2. **WhatsApp Web Load**: Navigates to web.whatsapp.com
3. **Session Check**: Uses saved session or waits for QR scan
4. **Message Scan**: Finds unread messages with keywords
5. **Action File**: Creates markdown file in Needs_Action/
6. **Browser Close**: Closes browser to save resources

## Security Considerations

1. **Session Storage**: Session saved locally, protect the file
2. **No Cloud Sync**: Session data never leaves your machine
3. **Rate Limiting**: Minimum 30-second intervals to avoid detection
4. **Logout Option**: Can clear session with `--logout` flag

## Troubleshooting

| Issue | Solution |
|-------|----------|
| QR code shows every time | Session not saving - check write permissions |
| No messages detected | Check keyword list, verify unread messages exist |
| Browser crashes | Update Playwright: `playwright install chromium` |
| WhatsApp Web slow | Increase check interval to 60+ seconds |
| "Too many requests" | WhatsApp rate limiting - wait 1 hour |

## Example Output

```
2026-03-03 10:30:00 - WhatsAppWatcher - INFO - Starting WhatsAppWatcher
2026-03-03 10:30:00 - WhatsAppWatcher - INFO - Vault path: /path/to/vault
2026-03-03 10:30:05 - WhatsAppWatcher - INFO - Session loaded from ~/.whatsapp_session
2026-03-03 10:30:08 - WhatsAppWatcher - INFO - WhatsApp Web loaded
2026-03-03 10:30:15 - WhatsAppWatcher - INFO - Found 1 new message(s)
2026-03-03 10:30:16 - WhatsAppWatcher - INFO - Created action file: WHATSAPP_20260303_103000_John_Smith.md
```

## Advanced: Headless Mode

For background operation:

```python
# In whatsapp_watcher.py, modify launch options:
browser = p.chromium.launch_persistent_context(
    self.session_path,
    headless=True  # Run without visible browser
)
```

Note: WhatsApp Web may detect and block headless browsers.

## Alternative: WhatsApp Business API

For production use, consider official API:

- [WhatsApp Business Platform](https://business.whatsapp.com/)
- More reliable, ToS-compliant
- Requires business verification
- Supports webhooks for real-time updates

---

*Part of AI Employee Silver Tier - WhatsApp Integration*
