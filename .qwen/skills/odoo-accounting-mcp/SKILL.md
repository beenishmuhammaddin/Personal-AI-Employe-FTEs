---
name: odoo-accounting-mcp
description: |
  Model Context Protocol (MCP) server for Odoo Community Edition accounting integration.
  Provides tools for creating invoices, recording payments, tracking expenses,
  and generating financial reports. Integrates with AI Employee for automated
  accounting workflows.
  
  Requires Odoo 19+ Community Edition (self-hosted, local).
---

# Odoo Accounting MCP Server

MCP server for Odoo Community Edition accounting operations.

## Prerequisites

1. **Odoo 19+ Community Edition**
   - Self-hosted on local machine or cloud VM
   - Accounting module enabled
   - API access configured

2. **Odoo Database Credentials**
   - Database URL
   - Database name
   - Username (email)
   - API Key (not password)

3. **Install Dependencies**
   ```bash
   npm install @modelcontextprotocol/sdk
   npm install xmlrpc  # For Odoo XML-RPC API
   ```

## Odoo Setup

### Step 1: Get Your API Key

1. Log in to Odoo
2. Go to: **Settings** → **My Profile**
3. Click **"Generate API Key"**
4. Copy the key (save it securely)

### Step 2: Configure Environment Variables

Create `.env` file:

```bash
ODOO_URL=http://localhost:8069
ODOO_DATABASE=your_database_name
ODOO_USERNAME=your_email@example.com
ODOO_API_KEY=your_api_key_here
```

## Usage

### Start Odoo MCP Server

```bash
# Start the server
node odoo-mcp-server.js

# Or with npx (if published)
npx odoo-mcp-server --port 8810
```

### Configure in Claude Code

Add to `~/.config/claude-code/mcp.json`:

```json
{
  "servers": [
    {
      "name": "odoo",
      "command": "node",
      "args": ["/path/to/odoo-mcp-server/index.js"],
      "env": {
        "ODOO_URL": "http://localhost:8069",
        "ODOO_DATABASE": "your_db",
        "ODOO_USERNAME": "your@email.com",
        "ODOO_API_KEY": "your_api_key"
      }
    }
  ]
}
```

## Available Tools

### `create_invoice`

Create a new customer invoice in Odoo.

**Parameters:**
- `partner_id` (number, required): Customer/partner ID
- `invoice_date` (string, required): Invoice date (YYYY-MM-DD)
- `due_date` (string, required): Due date (YYYY-MM-DD)
- `lines` (array, required): Invoice line items
  - `name` (string): Description
  - `quantity` (number): Quantity
  - `price_unit` (number): Unit price
  - `account_id` (number, optional): Account ID

**Example:**
```json
{
  "partner_id": 12,
  "invoice_date": "2026-03-04",
  "due_date": "2026-03-19",
  "lines": [
    {
      "name": "Website Redesign Services",
      "quantity": 1,
      "price_unit": 2500.00
    }
  ]
}
```

### `record_payment`

Record a customer payment.

**Parameters:**
- `invoice_id` (number, required): Invoice ID
- `amount` (number, required): Payment amount
- `payment_date` (string, required): Payment date
- `payment_method` (string): Payment method (bank, cash, etc.)

**Example:**
```json
{
  "invoice_id": 45,
  "amount": 2500.00,
  "payment_date": "2026-03-10",
  "payment_method": "bank_transfer"
}
```

### `search_invoices`

Search for invoices.

**Parameters:**
- `domain` (array, optional): Odoo domain filter
- `limit` (number, optional): Maximum results (default: 10)

**Example:**
```json
{
  "domain": [["state", "=", "draft"]],
  "limit": 5
}
```

### `get_financial_summary`

Get financial summary for a period.

**Parameters:**
- `start_date` (string, required): Start date (YYYY-MM-DD)
- `end_date` (string, required): End date (YYYY-MM-DD)

**Example:**
```json
{
  "start_date": "2026-03-01",
  "end_date": "2026-03-31"
}
```

### `create_expense`

Record a business expense.

**Parameters:**
- `name` (string, required): Expense description
- `amount` (number, required): Amount
- `date` (string, required): Expense date
- `category` (string, optional): Expense category

**Example:**
```json
{
  "name": "Office Supplies",
  "amount": 150.00,
  "date": "2026-03-04",
  "category": "Office Expenses"
}
```

## Integration with AI Employee

### Workflow: Invoice Client

1. **Gmail Watcher** detects invoice request
2. **Orchestrator** processes with Qwen Code
3. **Odoo MCP** creates invoice via `create_invoice`
4. **Email MCP** sends invoice to client
5. **Accounting** logs transaction in vault

### Example: Create Invoice from Email Request

```javascript
// MCP call from AI Employee
await mcp.callTool('create_invoice', {
  partner_id: 12,  // Client ID in Odoo
  invoice_date: '2026-03-04',
  due_date: '2026-03-19',
  lines: [
    {
      name: 'Website Redesign Consulting',
      quantity: 1,
      price_unit: 2500.00
    }
  ]
});
```

## Odoo JSON-RPC API Reference

Odoo 19+ uses JSON-RPC for external API calls:

**Endpoint:** `{ODOO_URL}/jsonrpc`

**Authentication:**
```javascript
{
  "jsonrpc": "2.0",
  "method": "call",
  "params": {
    "service": "common",
    "method": "authenticate",
    "args": [db, username, api_key, {}]
  },
  "id": 1
}
```

**Execute Method:**
```javascript
{
  "jsonrpc": "2.0",
  "method": "call",
  "params": {
    "service": "object",
    "method": "execute_kw",
    "args": [db, uid, api_key, model, method, params]
  },
  "id": 2
}
```

## Error Handling

| Error | Cause | Solution |
|-------|-------|----------|
| `Authentication failed` | Wrong API key | Regenerate API key in Odoo |
| `Database not found` | Wrong DB name | Check database name |
| `Access denied` | Insufficient permissions | Grant accounting access to user |
| `Connection refused` | Odoo not running | Start Odoo server |

## Example Server Code

```javascript
#!/usr/bin/env node
import { McpServer } from '@modelcontextprotocol/sdk/server/mcp.js';
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js';
import xmlrpc from 'xmlrpc';

const server = new McpServer({
  name: 'odoo-mcp-server',
  version: '1.0.0',
});

// Odoo configuration
const ODOO_CONFIG = {
  url: process.env.ODOO_URL || 'http://localhost:8069',
  database: process.env.ODOO_DATABASE,
  username: process.env.ODOO_USERNAME,
  apiKey: process.env.ODOO_API_KEY,
};

let uid = null;

// Authenticate with Odoo
async function authenticate() {
  const client = xmlrpc.createClient(`${ODOO_CONFIG.url}/xmlrpc/2/common`);
  
  return new Promise((resolve, reject) => {
    client.methodCall('authenticate', [
      ODOO_CONFIG.database,
      ODOO_CONFIG.username,
      ODOO_CONFIG.apiKey,
      {}
    ], (error, value) => {
      if (error) {
        reject(error);
      } else {
        uid = value;
        resolve(value);
      }
    });
  });
}

// Execute Odoo method
async function execute(model, method, args = [], kwargs = {}) {
  const client = xmlrpc.createClient(`${ODOO_CONFIG.url}/xmlrpc/2/object`);
  
  return new Promise((resolve, reject) => {
    client.methodCall('execute_kw', [
      ODOO_CONFIG.database,
      uid,
      ODOO_CONFIG.apiKey,
      model,
      method,
      args,
      kwargs
    ], (error, value) => {
      if (error) {
        reject(error);
      } else {
        resolve(value);
      }
    });
  });
}

// Create invoice tool
server.tool(
  'create_invoice',
  'Create a new customer invoice in Odoo',
  {
    partner_id: { type: 'number', required: true, description: 'Customer ID' },
    invoice_date: { type: 'string', required: true, description: 'Invoice date (YYYY-MM-DD)' },
    due_date: { type: 'string', required: true, description: 'Due date (YYYY-MM-DD)' },
    lines: {
      type: 'array',
      required: true,
      description: 'Invoice line items',
      items: {
        type: 'object',
        properties: {
          name: { type: 'string' },
          quantity: { type: 'number' },
          price_unit: { type: 'number' }
        }
      }
    }
  },
  async ({ partner_id, invoice_date, due_date, lines }) => {
    try {
      if (!uid) await authenticate();
      
      const invoiceData = {
        move_type: 'out_invoice',
        partner_id: partner_id,
        invoice_date: invoice_date,
        invoice_date_due: due_date,
        invoice_line_ids: lines.map(line => [0, 0, {
          name: line.name,
          quantity: line.quantity,
          price_unit: line.price_unit
        }])
      };
      
      const invoiceId = await execute('account.move', 'create', [invoiceData]);
      
      return {
        content: [{
          type: 'text',
          text: `✅ Invoice created successfully!\n\nInvoice ID: ${invoiceId}\nPartner ID: ${partner_id}\nDue Date: ${due_date}`
        }]
      };
    } catch (error) {
      return {
        content: [{
          type: 'text',
          text: `❌ Error creating invoice: ${error.message}`
        }],
        isError: true
      };
    }
  }
);

// Start server
const transport = new StdioServerTransport();
await server.connect(transport);
```

## Testing

```bash
# Test server connection
node odoo-mcp-server.js --test

# Test authentication
node -e "
const odoo = require('./odoo-mcp-client.js');
odoo.authenticate().then(uid => console.log('Authenticated as:', uid));
"
```

---

*Part of AI Employee Gold Tier - Odoo Accounting Integration*
