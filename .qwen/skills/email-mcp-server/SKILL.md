---
name: email-mcp-server
description: |
  Model Context Protocol (MCP) server for sending emails via Gmail.
  Provides tools for sending, drafting, and searching emails.
  Integrates with AI Employee for automated email responses.
---

# Email MCP Server

MCP server for email operations (send, draft, search) via Gmail API.

## Prerequisites

1. **Google Cloud Project Setup**
   - Go to [Google Cloud Console](https://console.cloud.google.com/)
   - Create a new project or select existing
   - Enable Gmail API
   - Create OAuth 2.0 credentials (Desktop app)
   - Download `credentials.json`

2. **Install Dependencies**
   ```bash
   npm install @modelcontextprotocol/sdk
   pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client
   ```

## Usage

### Start Email MCP Server

```bash
# Start the server
node email-mcp-server.js

# Or with npx (if published)
npx email-mcp-server --port 8809
```

### Configure in Claude Code

Add to `~/.config/claude-code/mcp.json`:

```json
{
  "servers": [
    {
      "name": "email",
      "command": "node",
      "args": ["/path/to/email-mcp-server/index.js"],
      "env": {
        "GMAIL_CREDENTIALS": "/path/to/credentials.json",
        "GMAIL_TOKEN": "/path/to/token.json"
      }
    }
  ]
}
```

## Available Tools

### `send_email`

Send an email immediately.

**Parameters:**
- `to` (string, required): Recipient email address
- `subject` (string, required): Email subject
- `body` (string, required): Email body (plain text or HTML)
- `cc` (string, optional): CC recipients
- `bcc` (string, optional): BCC recipients
- `attachments` (array, optional): File paths to attach

**Example:**
```json
{
  "to": "client@example.com",
  "subject": "Invoice #1234",
  "body": "Please find attached your invoice.",
  "attachments": ["/path/to/invoice.pdf"]
}
```

### `draft_email`

Create a draft email (doesn't send).

**Parameters:** Same as `send_email`

**Example:**
```json
{
  "to": "client@example.com",
  "subject": "Proposal",
  "body": "Here is the proposal we discussed..."
}
```

### `search_emails`

Search Gmail for messages.

**Parameters:**
- `query` (string, required): Gmail search query
- `maxResults` (number, optional): Maximum results (default: 10)

**Example:**
```json
{
  "query": "is:unread from:client@example.com",
  "maxResults": 5
}
```

### `mark_read`

Mark emails as read.

**Parameters:**
- `messageIds` (array of strings, required): Message IDs to mark

**Example:**
```json
{
  "messageIds": ["18d4f2a3b5c6e7f8", "18d4f2a3b5c6e7f9"]
}
```

## Integration with AI Employee

### Workflow: Reply to Client Email

1. **Gmail Watcher** detects new email → Creates action file
2. **Orchestrator** processes with Qwen Code
3. **Qwen Code** drafts reply using `draft_email` tool
4. **HITL** Human reviews draft in `/Pending_Approval`
5. **Email MCP** sends email after approval

### Example: Invoice Email

```javascript
// MCP call from AI Employee
await mcp.callTool('send_email', {
  to: 'john.smith@example.com',
  subject: 'Invoice #INV-2026-001 - Website Redesign',
  body: `
Dear John,

Please find attached your invoice for the Website Redesign project.

Invoice Details:
- Amount: $2,500.00
- Due Date: March 18, 2026
- Terms: Net 15 days

Thank you for your business!

Best regards,
AI Employee
  `,
  attachments: ['/path/to/Invoices/INV-2026-001_John_Smith.md']
});
```

## Security Considerations

1. **Credentials**: Store in environment variables, never in code
2. **Token Management**: Refresh tokens automatically
3. **Rate Limiting**: Gmail API has quotas (250 units/user/second)
4. **Scopes**: Use minimum required scope (`gmail.send` for sending only)

## Error Handling

| Error | Cause | Solution |
|-------|-------|----------|
| `Invalid Credentials` | Token expired | Re-authenticate |
| `Quota Exceeded` | Rate limit | Wait and retry |
| `Invalid Recipient` | Bad email format | Validate email |
| `Attachment Too Large` | >25MB | Use Google Drive link |

## Example Server Code

```javascript
#!/usr/bin/env node
import { McpServer } from '@modelcontextprotocol/sdk/server/mcp.js';
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js';
import { google } from 'google-auth-library';
import fs from 'fs';

const server = new McpServer({
  name: 'email-mcp-server',
  version: '1.0.0',
});

// Gmail API setup
const SCOPES = ['https://www.googleapis.com/auth/gmail.send'];
const CREDENTIALS_PATH = process.env.GMAIL_CREDENTIALS || 'credentials.json';
const TOKEN_PATH = process.env.GMAIL_TOKEN || 'token.json';

async function getGmailService() {
  const credentials = JSON.parse(fs.readFileSync(CREDENTIALS_PATH, 'utf8'));
  const auth = new google.auth.OAuth2(
    credentials.client_id,
    credentials.client_secret,
    credentials.redirect_uris[0]
  );
  
  if (fs.existsSync(TOKEN_PATH)) {
    const token = JSON.parse(fs.readFileSync(TOKEN_PATH, 'utf8'));
    auth.setCredentials(token);
  }
  
  return google.gmail({ version: 'v1', auth });
}

// Send email tool
server.tool(
  'send_email',
  'Send an email via Gmail',
  {
    to: { type: 'string', required: true },
    subject: { type: 'string', required: true },
    body: { type: 'string', required: true },
    cc: { type: 'string', required: false },
    bcc: { type: 'string', required: false },
    attachments: { type: 'array', required: false }
  },
  async ({ to, subject, body, cc, bcc, attachments }) => {
    const gmail = await getGmailService();
    
    const message = [
      `To: ${to}`,
      `Cc: ${cc || ''}`,
      `Bcc: ${bcc || ''}`,
      `Subject: ${subject}`,
      '',
      body
    ].join('\n');
    
    const encodedMessage = Buffer.from(message)
      .toString('base64')
      .replace(/\+/g, '-')
      .replace(/\//g, '_')
      .replace(/=+$/, '');
    
    const response = await gmail.users.messages.send({
      userId: 'me',
      requestBody: { raw: encodedMessage }
    });
    
    return {
      content: [{ type: 'text', text: `Email sent! Message ID: ${response.data.id}` }]
    };
  }
);

// Start server
const transport = new StdioServerTransport();
await server.connect(transport);
```

## Testing

```bash
# Test server is running
node email-mcp-server.js --test

# Send test email
node -e "
const mcp = require('./email-mcp-client.js');
mcp.callTool('send_email', {
  to: 'test@example.com',
  subject: 'Test',
  body: 'This is a test email'
});
"
```

---

*Part of AI Employee Silver Tier - Email Integration*
