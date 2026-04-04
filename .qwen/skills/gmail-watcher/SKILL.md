---
name: gmail-watcher
description: |
  Monitor Gmail for new important emails and create action files in Obsidian vault.
  Uses Gmail API to watch for unread, important messages and converts them into
  actionable markdown files for AI Employee processing.
---

# Gmail Watcher Skill

Monitor Gmail and create action files for new important emails.

## Prerequisites

1. **Google Cloud Project Setup**
   - Go to [Google Cloud Console](https://console.cloud.google.com/)
   - Create a new project or select existing
   - Enable Gmail API
   - Create OAuth 2.0 credentials
   - Download `credentials.json`

2. **Install Dependencies**
   ```bash
   pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client
   ```

3. **Initial Authentication**
   ```bash
   python gmail_watcher.py --auth
   ```

## Usage

### Run Gmail Watcher

```bash
# Continuous monitoring (checks every 120 seconds)
python gmail_watcher.py /path/to/AI_Employee_Vault

# Custom check interval
python gmail_watcher.py /path/to/AI_Employee_Vault --interval 60

# One-time check (for testing)
python gmail_watcher.py /path/to/AI_Employee_Vault --once
```

### Authentication Flow

First time setup:

```bash
# Generate token file
python gmail_watcher.py --auth

# This will:
# 1. Open browser for OAuth consent
# 2. Save token to ~/.gmail_token.json
# 3. Ready for automated access
```

## Configuration

### Environment Variables

Create `.env` file:

```bash
GMAIL_CLIENT_ID=your_client_id
GMAIL_CLIENT_SECRET=your_client_secret
GMAIL_REDIRECT_URI=http://localhost
VAULT_PATH=/path/to/AI_Employee_Vault
```

### Filter Settings

Edit `gmail_watcher.py` to customize filters:

```python
# Only watch important/unread emails
query = 'is:unread is:important'

# Or custom labels
query = 'label:inbox -label:processed'

# Keyword filtering
keywords = ['invoice', 'payment', 'urgent', 'asap']
```

## Action File Format

Created files follow this schema:

```markdown
---
type: email
from: sender@example.com
subject: Invoice Request
received: 2026-03-03T10:30:00
priority: high
status: pending
message_id: 18d4f2a3b5c6e7f8
---

# Email Content

{email body snippet}

## Suggested Actions

- [ ] Reply to sender
- [ ] Forward to relevant party
- [ ] Archive after processing
```

## Integration with AI Employee

The watcher creates files in `Needs_Action/` folder:

```
AI_Employee_Vault/
├── Needs_Action/
│   └── EMAIL_18d4f2a3b5c6e7f8.md  ← Created by Gmail Watcher
├── Plans/
│   └── PLAN_reply_email_...md      ← Created by Orchestrator
└── Done/
    └── EMAIL_...md                 ← Moved when complete
```

## Security Considerations

1. **Never commit** `token.json` or `credentials.json` to git
2. Use **limited scope**: `https://www.googleapis.com/auth/gmail.readonly`
3. **Rotate credentials** monthly
4. **Review granted permissions** in Google Account settings

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `TokenExpiredError` | Run `--auth` to refresh token |
| `Gmail API not enabled` | Enable in Google Cloud Console |
| `No new messages` | Check query filter, verify emails are unread |
| `Rate limit exceeded` | Increase check interval |

## Example Output

```
2026-03-03 10:30:00 - GmailWatcher - INFO - Starting GmailWatcher
2026-03-03 10:30:00 - GmailWatcher - INFO - Vault path: /path/to/vault
2026-03-03 10:32:00 - GmailWatcher - INFO - Found 2 new message(s)
2026-03-03 10:32:01 - GmailWatcher - INFO - Created action file: EMAIL_18d4f2a3b5c6e7f8.md
2026-03-03 10:32:01 - GmailWatcher - INFO - Created action file: EMAIL_18d4f2a3b5c6e7f9.md
```

## Advanced: Push Notifications

For real-time updates (advanced):

```python
# Set up Gmail push notifications
watch_response = service.users().watch(
    userId='me',
    body={
        'topicName': 'projects/your-project/topics/gmail',
        'labelIds': ['INBOX']
    }
).execute()
```

Requires Google Cloud Pub/Sub setup.

---

*Part of AI Employee Silver Tier - Gmail Integration*
