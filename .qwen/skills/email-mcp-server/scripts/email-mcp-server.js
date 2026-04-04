#!/usr/bin/env node
/**
 * Email MCP Server - Model Context Protocol server for Gmail operations.
 * 
 * Provides tools for:
 * - Sending emails
 * - Creating drafts
 * - Searching emails
 * - Marking emails as read
 * 
 * Usage:
 *   node email-mcp-server.js
 * 
 * Configuration:
 *   Set GMAIL_CREDENTIALS and GMAIL_TOKEN environment variables
 */

import { McpServer } from '@modelcontextprotocol/sdk/server/mcp.js';
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js';
import { google } from 'google-auth-library';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

// Gmail API setup
const SCOPES = ['https://www.googleapis.com/auth/gmail.send', 'https://www.googleapis.com/auth/gmail.readonly'];
const CREDENTIALS_PATH = process.env.GMAIL_CREDENTIALS || path.join(__dirname, 'credentials.json');
const TOKEN_PATH = process.env.GMAIL_TOKEN || path.join(__dirname, 'token.json');

const server = new McpServer({
  name: 'email-mcp-server',
  version: '1.0.0',
});

/**
 * Get authenticated Gmail service
 */
async function getGmailService() {
  if (!fs.existsSync(CREDENTIALS_PATH)) {
    throw new Error(`Credentials file not found: ${CREDENTIALS_PATH}`);
  }
  
  const credentials = JSON.parse(fs.readFileSync(CREDENTIALS_PATH, 'utf8'));
  const auth = new google.auth.OAuth2(
    credentials.client_id,
    credentials.client_secret,
    credentials.redirect_uris?.[0] || 'http://localhost'
  );
  
  if (fs.existsSync(TOKEN_PATH)) {
    const token = JSON.parse(fs.readFileSync(TOKEN_PATH, 'utf8'));
    auth.setCredentials(token);
  } else {
    throw new Error('Token file not found. Run authentication first.');
  }
  
  return google.gmail({ version: 'v1', auth });
}

/**
 * Create MIME message format
 */
function createMessage(to, subject, body, cc, bcc, attachments) {
  let message = [
    `To: ${to}`,
    `Subject: ${subject}`,
  ];
  
  if (cc) message.push(`Cc: ${cc}`);
  if (bcc) message.push(`Bcc: ${bcc}`);
  message.push('MIME-Version: 1.0');
  message.push('Content-Type: text/plain; charset="utf-8"');
  message.push('');
  message.push(body);
  
  return Buffer.from(message.join('\n'))
    .toString('base64')
    .replace(/\+/g, '-')
    .replace(/\//g, '_')
    .replace(/=+$/, '');
}

/**
 * Send email tool
 */
server.tool(
  'send_email',
  'Send an email via Gmail API. Use this tool to send emails to recipients.',
  {
    to: { 
      type: 'string', 
      description: 'Recipient email address',
      required: true 
    },
    subject: { 
      type: 'string', 
      description: 'Email subject line',
      required: true 
    },
    body: { 
      type: 'string', 
      description: 'Email body content (plain text)',
      required: true 
    },
    cc: { 
      type: 'string', 
      description: 'CC recipients (comma-separated)',
      required: false 
    },
    bcc: { 
      type: 'string', 
      description: 'BCC recipients (comma-separated)',
      required: false 
    }
  },
  async ({ to, subject, body, cc, bcc }) => {
    try {
      const gmail = await getGmailService();
      
      const rawMessage = createMessage(to, subject, body, cc, bcc, null);
      
      const response = await gmail.users.messages.send({
        userId: 'me',
        requestBody: { raw: rawMessage }
      });
      
      return {
        content: [
          { 
            type: 'text', 
            text: `✅ Email sent successfully!\n\nTo: ${to}\nSubject: ${subject}\nMessage ID: ${response.data.id}\nThread ID: ${response.data.threadId}` 
          }
        ]
      };
    } catch (error) {
      return {
        content: [
          { 
            type: 'text', 
            text: `❌ Error sending email: ${error.message}` 
          }
        ],
        isError: true
      };
    }
  }
);

/**
 * Create draft email tool
 */
server.tool(
  'draft_email',
  'Create a draft email without sending. Use this to prepare emails for review.',
  {
    to: { 
      type: 'string', 
      description: 'Recipient email address',
      required: true 
    },
    subject: { 
      type: 'string', 
      description: 'Email subject line',
      required: true 
    },
    body: { 
      type: 'string', 
      description: 'Email body content',
      required: true 
    },
    cc: { 
      type: 'string', 
      description: 'CC recipients',
      required: false 
    }
  },
  async ({ to, subject, body, cc }) => {
    try {
      const gmail = await getGmailService();
      
      const rawMessage = createMessage(to, subject, body, cc, null, null);
      
      const response = await gmail.users.drafts.create({
        userId: 'me',
        requestBody: {
          message: { raw: rawMessage }
        }
      });
      
      return {
        content: [
          { 
            type: 'text', 
            text: `✅ Draft created successfully!\n\nTo: ${to}\nSubject: ${subject}\nDraft ID: ${response.data.id}\n\nThe draft is saved in your Gmail Drafts folder for review.` 
          }
        ]
      };
    } catch (error) {
      return {
        content: [
          { 
            type: 'text', 
            text: `❌ Error creating draft: ${error.message}` 
          }
        ],
        isError: true
      };
    }
  }
);

/**
 * Search emails tool
 */
server.tool(
  'search_emails',
  'Search Gmail for messages matching a query. Returns message snippets and metadata.',
  {
    query: { 
      type: 'string', 
      description: 'Gmail search query (e.g., "is:unread from:client@example.com")',
      required: true 
    },
    maxResults: { 
      type: 'number', 
      description: 'Maximum number of results (default: 10)',
      required: false,
      default: 10
    }
  },
  async ({ query, maxResults }) => {
    try {
      const gmail = await getGmailService();
      
      const response = await gmail.users.messages.list({
        userId: 'me',
        q: query,
        maxResults: maxResults
      });
      
      const messages = response.data.messages || [];
      
      if (messages.length === 0) {
        return {
          content: [
            { 
              type: 'text', 
              text: `No messages found for query: "${query}"` 
            }
          ]
        };
      }
      
      // Get full details for each message
      const details = await Promise.all(
        messages.map(async (msg) => {
          const full = await gmail.users.messages.get({
            userId: 'me',
            id: msg.id
          });
          return full.data;
        })
      );
      
      const results = details.map((msg) => {
        const headers = msg.payload.headers;
        return {
          id: msg.id,
          from: headers.find(h => h.name === 'From')?.value,
          subject: headers.find(h => h.name === 'Subject')?.value,
          date: headers.find(h => h.name === 'Date')?.value,
          snippet: msg.snippet
        };
      });
      
      return {
        content: [
          { 
            type: 'text', 
            text: `Found ${results.length} message(s):\n\n` + 
                  results.map((r, i) => 
                    `${i + 1}. From: ${r.from}\n   Subject: ${r.subject}\n   Date: ${r.date}\n   Snippet: ${r.snippet}\n`
                  ).join('\n')
          }
        ]
      };
    } catch (error) {
      return {
        content: [
          { 
            type: 'text', 
            text: `❌ Error searching emails: ${error.message}` 
          }
        ],
        isError: true
      };
    }
  }
);

/**
 * Mark emails as read tool
 */
server.tool(
  'mark_read',
  'Mark emails as read in Gmail. Provide message IDs to mark.',
  {
    messageIds: { 
      type: 'array', 
      description: 'List of message IDs to mark as read',
      required: true,
      items: { type: 'string' }
    }
  },
  async ({ messageIds }) => {
    try {
      const gmail = await getGmailService();
      
      await gmail.users.messages.batchModify({
        userId: 'me',
        requestBody: {
          ids: messageIds,
          removeLabelIds: ['UNREAD']
        }
      });
      
      return {
        content: [
          { 
            type: 'text', 
            text: `✅ Marked ${messageIds.length} message(s) as read` 
          }
        ]
      };
    } catch (error) {
      return {
        content: [
          { 
            type: 'text', 
            text: `❌ Error marking emails as read: ${error.message}` 
          }
        ],
        isError: true
      };
    }
  }
);

// Start server
async function main() {
  console.error('Starting Email MCP Server...');
  console.error(`Credentials: ${CREDENTIALS_PATH}`);
  console.error(`Token: ${TOKEN_PATH}`);
  
  const transport = new StdioServerTransport();
  await server.connect(transport);
  
  console.error('Email MCP Server running on stdio');
}

main().catch((error) => {
  console.error('Fatal error:', error);
  process.exit(1);
});
