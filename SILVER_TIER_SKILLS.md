# Silver Tier Skills - AI Employee

**Complete collection of Silver Tier skills for Personal AI Employee Hackathon**

---

## 📋 Silver Tier Requirements Checklist

From the hackathon document, Silver Tier requires:

- [x] **Two or more Watcher scripts** (Gmail + WhatsApp + File System)
- [x] **Automatically Post on LinkedIn** for business promotion
- [x] **Claude/Qwen reasoning loop** that creates Plan.md files
- [x] **One working MCP server** for external action (Email MCP)
- [x] **Human-in-the-loop approval workflow** for sensitive actions
- [x] **Basic scheduling** via cron or Task Scheduler

---

## 🎯 Available Silver Tier Skills

### 1. Gmail Watcher
**Location:** `.qwen/skills/gmail-watcher/`

**Purpose:** Monitor Gmail for new important emails and create action files.

**Features:**
- OAuth 2.0 authentication
- Keyword filtering (urgent, invoice, payment, etc.)
- Automatic action file creation
- State persistence (no duplicate processing)

**Usage:**
```bash
# Authenticate (first time)
python gmail_watcher.py --auth

# Run watcher
python gmail_watcher.py /path/to/vault --interval 120
```

**Dependencies:**
```bash
pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client
```

---

### 2. WhatsApp Watcher
**Location:** `.qwen/skills/whatsapp-watcher/`

**Purpose:** Monitor WhatsApp Web for messages containing important keywords.

**Features:**
- Playwright-based browser automation
- Persistent session (QR scan once)
- Keyword filtering
- Headless operation

**Usage:**
```bash
# Run watcher (first time requires QR scan)
python whatsapp_watcher.py /path/to/vault --interval 30

# One-time check
python whatsapp_watcher.py /path/to/vault --once
```

**Dependencies:**
```bash
pip install playwright
playwright install chromium
```

**⚠️ Warning:** Automated WhatsApp access may violate ToS. Use WhatsApp Business API for production.

---

### 3. LinkedIn Poster
**Location:** `.qwen/skills/linkedin-poster/`

**Purpose:** Automatically post updates to LinkedIn for business promotion.

**Features:**
- Human-in-the-loop approval (all posts require approval)
- Session persistence
- Image attachment support
- Scheduled posting

**Usage:**
```bash
# Login (first time)
python linkedin_poster.py --login

# Create post (requires approval)
python linkedin_poster.py --post "Your post content here"

# List pending posts
python linkedin_poster.py --list-pending

# Approve and publish
python linkedin_poster.py --approve 1
```

**Dependencies:**
```bash
pip install playwright python-dotenv
playwright install chromium
```

---

### 4. Email MCP Server
**Location:** `.qwen/skills/email-mcp-server/`

**Purpose:** Model Context Protocol server for sending emails via Gmail API.

**Features:**
- Send emails
- Create drafts
- Search emails
- Mark as read

**Tools Available:**
- `send_email` - Send email immediately
- `draft_email` - Create draft for review
- `search_emails` - Search Gmail
- `mark_read` - Mark emails as read

**Usage:**
```bash
# Start server
node email-mcp-server.js

# Configure in Claude Code
# Add to ~/.config/claude-code/mcp.json
```

**Dependencies:**
```bash
npm install @modelcontextprotocol/sdk
pip install google-auth google-auth-oauthlib google-api-python-client
```

---

### 5. Human-in-the-Loop (HITL) Approval
**Location:** `.qwen/skills/human-in-the-loop-approval/`

**Purpose:** File-based approval workflow for sensitive AI actions.

**Features:**
- `/Pending_Approval` - AI creates requests here
- `/Approved` - Human moves here to approve
- `/Rejected` - Human moves here to reject
- Automatic execution of approved actions
- Audit logging

**Approval Categories:**
| Action | Threshold | Approval Required |
|--------|-----------|-------------------|
| Payments | > $200 or new payee | ✅ Always |
| Email Send | New contacts, bulk | ✅ Always |
| Social Posts | All posts | ✅ Always |
| File Delete | Any | ✅ Always |
| Categorization | Any | ❌ Auto-approved |

**Workflow:**
```
AI Creates Request → Human Reviews → Move to /Approved → Execute → Log → Done
```

---

### 6. Task Scheduler
**Location:** `.qwen/skills/task-scheduler/`

**Purpose:** Schedule automated tasks using system schedulers.

**Supported Platforms:**
- Windows Task Scheduler
- macOS cron/launchd
- Linux cron/systemd

**Example Schedules:**

**Windows:**
```powershell
# Daily Briefing at 8 AM
schtasks /Create /TN "AI Employee - Daily Briefing" ^
  /TR "python orchestrator.py vault --once" ^
  /SC DAILY /ST 08:00 /RL HIGHEST
```

**macOS/Linux:**
```bash
# Daily Briefing at 8 AM
0 8 * * * python orchestrator.py vault --once

# Hourly Orchestrator
0 * * * * python orchestrator.py vault --once
```

**Common Tasks:**
- Daily CEO Briefing (8 AM)
- Hourly Orchestrator Run
- Weekly Business Audit (Sunday 10 PM)
- Monthly Report (1st of month, 9 AM)

---

## 📁 Complete Skill Directory Structure

```
.qwen/skills/
├── browsing-with-playwright/      # Existing (Bronze)
│   ├── SKILL.md
│   ├── references/
│   │   └── playwright-tools.md
│   └── scripts/
│       ├── mcp-client.py
│       ├── start-server.sh
│       ├── stop-server.sh
│       └── verify.py
│
├── gmail-watcher/                  # NEW (Silver)
│   ├── SKILL.md
│   └── scripts/
│       └── gmail_watcher.py
│
├── whatsapp-watcher/               # NEW (Silver)
│   ├── SKILL.md
│   └── scripts/
│       └── whatsapp_watcher.py
│
├── linkedin-poster/                # NEW (Silver)
│   ├── SKILL.md
│   └── scripts/
│       └── linkedin_poster.py
│
├── email-mcp-server/               # NEW (Silver)
│   ├── SKILL.md
│   └── scripts/
│       └── email-mcp-server.js
│
├── human-in-the-loop-approval/     # NEW (Silver)
│   └── SKILL.md
│
└── task-scheduler/                 # NEW (Silver)
    └── SKILL.md
```

---

## 🚀 Quick Start Guide

### Step 1: Install All Dependencies

```bash
# Python dependencies
pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client
pip install playwright python-dotenv
playwright install chromium

# Node.js dependencies
npm install @modelcontextprotocol/sdk
```

### Step 2: Set Up Credentials

Create `.env` file in project root:

```bash
# Gmail API
GMAIL_CLIENT_ID=your_client_id
GMAIL_CLIENT_SECRET=your_client_secret

# LinkedIn
LINKEDIN_EMAIL=your@email.com
LINKEDIN_PASSWORD=your_password

# Vault Path
VAULT_PATH=/path/to/AI_Employee_Vault
```

### Step 3: Authenticate Services

```bash
# Gmail (first time)
python .qwen/skills/gmail-watcher/scripts/gmail_watcher.py --auth

# LinkedIn (first time)
python .qwen/skills/linkedin-poster/scripts/linkedin_poster.py --login
```

### Step 4: Configure MCP Server

Add to `~/.config/claude-code/mcp.json`:

```json
{
  "servers": [
    {
      "name": "email",
      "command": "node",
      "args": ["/path/to/email-mcp-server/scripts/email-mcp-server.js"],
      "env": {
        "GMAIL_CREDENTIALS": "/path/to/credentials.json",
        "GMAIL_TOKEN": "/path/to/token.json"
      }
    }
  ]
}
```

### Step 5: Set Up Scheduling

**Windows:**
```powershell
# Daily briefing
schtasks /Create /TN "AI Employee - Daily Briefing" ^
  /TR "python C:\path\to\orchestrator.py C:\path\to\vault --once" ^
  /SC DAILY /ST 08:00 /RL HIGHEST
```

**macOS/Linux:**
```bash
crontab -e
# Add: 0 8 * * * python /path/to/orchestrator.py /path/to/vault --once
```

### Step 6: Test Full Workflow

1. **Drop test file** in `Inbox/`
2. **Watcher detects** → Creates action file in `Needs_Action/`
3. **Orchestrator processes** → Creates plan in `Plans/`
4. **Qwen Code executes** → Moves to `Done/`
5. **Check Dashboard** → Updated with completion

---

## 📊 Silver Tier vs Bronze Tier Comparison

| Feature | Bronze | Silver |
|---------|--------|--------|
| Watchers | 1 (File System) | 3 (File + Gmail + WhatsApp) |
| MCP Servers | 0 | 1 (Email) |
| Social Media | None | LinkedIn Auto-Post |
| Approval Workflow | Basic | Full HITL |
| Scheduling | Manual | Automated (cron/Task Scheduler) |
| Reasoning Loop | Manual Plans | Qwen Code Auto |
| Estimated Setup | 8-12 hours | 20-30 hours |

---

## ✅ Silver Tier Verification Checklist

Run these tests to verify Silver Tier completion:

### Watchers
- [ ] File System Watcher detects new files
- [ ] Gmail Watcher creates action files for new emails
- [ ] WhatsApp Watcher detects keyword messages

### Actions
- [ ] LinkedIn Poster creates approval requests
- [ ] Email MCP Server can send emails
- [ ] Qwen Code processes tasks automatically

### Safety
- [ ] HITL approval workflow works
- [ ] Sensitive actions require approval
- [ ] Audit logging is functional

### Scheduling
- [ ] Daily briefing scheduled
- [ ] Orchestrator runs periodically
- [ ] Tasks execute on schedule

---

## 📝 Next Steps (Gold Tier)

After completing Silver Tier, consider Gold Tier features:

1. **Odoo Accounting Integration** - Full ERP integration
2. **Facebook/Instagram Integration** - Social media management
3. **Twitter (X) Integration** - Tweet automation
4. **Weekly CEO Briefing** - Automated business audits
5. **Ralph Wiggum Loop** - Persistent agent execution
6. **Error Recovery** - Graceful degradation

---

## 📚 Resources

- [Hackathon Main Document](../Personal%20AI%20Employee%20Hackathon%200_%20Building%20Autonomous%20FTEs%20in%202026.md)
- [Obsidian Documentation](https://help.obsidian.md/)
- [Qwen Code Documentation](https://claude.com/product/claude-code)
- [Wednesday Research Meetings](https://us06web.zoom.us/j/87188707642?pwd=a9XloCsinvn1JzICbPc2YGUvWTbOTr.1)

---

*Silver Tier Skills Complete - Ready for Hackathon Submission!*
