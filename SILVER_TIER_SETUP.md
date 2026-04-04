# Silver Tier Setup Guide - AI Employee

**Complete guide to setting up and running Silver Tier features**

---

## 📋 Silver Tier Features

1. **Gmail Watcher** - Monitor Gmail for important emails
2. **LinkedIn Poster** - Auto-post to LinkedIn with HITL approval
3. **File System Watcher** - Monitor file drops (from Bronze Tier)
4. **Human-in-the-Loop Approval** - Safe approval workflow
5. **Task Scheduling** - Automated scheduling

---

## 🚀 Quick Start

### Step 1: Install Dependencies

```bash
# Navigate to project root
cd C:\Users\Hp\Documents\GitHub\Personal-AI-Employe-FTEs

# Install Python dependencies
pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client
pip install playwright python-dotenv

# Install Playwright browsers
playwright install chromium
```

### Step 2: Set Up LinkedIn Credentials

Create a `.env` file in the project root:

```bash
# Copy the example
copy .env.example .env

# Edit .env with your LinkedIn credentials
notepad .env
```

Add your credentials:
```
LINKEDIN_EMAIL=your@email.com
LINKEDIN_PASSWORD=your_password
VAULT_PATH=C:/Users/Hp/Documents/GitHub/Personal-AI-Employe-FTEs/AI_Employee_Vault
```

### Step 3: Authenticate Gmail (First Time Only)

```bash
cd C:\Users\Hp\Documents\GitHub\Personal-AI-Employe-FTEs\scripts

# Run Gmail authentication
python gmail_watcher.py --auth
```

This will:
1. Open your default browser
2. Show Google OAuth consent screen
3. Ask for Gmail access permission
4. Save token to `~/.gmail_token.json`

### Step 4: Authenticate LinkedIn (First Time Only)

```bash
cd C:\Users\Hp\Documents\GitHub\Personal-AI-Employe-FTEs\scripts

# Run LinkedIn login
python linkedin_poster.py --login
```

This will:
1. Open browser to LinkedIn login
2. Enter your credentials automatically
3. Handle 2FA if required (manual step)
4. Save session to `.linkedin_session/`

---

## 📖 Usage Guide

### Gmail Watcher

```bash
# Run continuously (checks every 2 minutes)
python gmail_watcher.py C:\Users\Hp\Documents\GitHub\Personal-AI-Employe-FTEs\AI_Employee_Vault

# Run once (for testing)
python gmail_watcher.py C:\Users\Hp\Documents\GitHub\Personal-AI-Employe-FTEs\AI_Employee_Vault --once

# Custom check interval (60 seconds)
python gmail_watcher.py C:\Users\Hp\Documents\GitHub\Personal-AI-Employe-FTEs\AI_Employee_Vault --interval 60
```

**What it does:**
- Checks Gmail for unread, important messages
- Creates action files in `Needs_Action/` folder
- Tracks processed messages (no duplicates)
- Logs activity to `Logs/gmail_YYYY-MM-DD.log`

### LinkedIn Poster

```bash
# Create a new post (requires approval)
python linkedin_poster.py --post "🚀 Excited to announce our new AI Employee service! #AI #Automation"

# List pending posts
python linkedin_poster.py --list-pending

# Approve and publish all pending posts
python linkedin_poster.py --approve

# Clear LinkedIn session (for re-login)
python linkedin_poster.py --logout
```

**Workflow:**
1. Create post → File created in `Pending_Approval/`
2. Review post → Move file to `Approved/`
3. Run `--approve` → Post published to LinkedIn
4. File moved to `Done/`

### File System Watcher (Bronze Tier)

```bash
# Run continuously
python filesystem_watcher.py C:\Users\Hp\Documents\GitHub\Personal-AI-Employe-FTEs\AI_Employee_Vault

# Run once
python filesystem_watcher.py C:\Users\Hp\Documents\GitHub\Personal-AI-Employe-FTEs\AI_Employee_Vault --once
```

### Orchestrator (Processes All Tasks)

```bash
# Run continuously (checks every 60 seconds)
python orchestrator.py C:\Users\Hp\Documents\GitHub\Personal-AI-Employe-FTEs\AI_Employee_Vault --interval 60

# Run once
python orchestrator.py C:\Users\Hp\Documents\GitHub\Personal-AI-Employe-FTEs\AI_Employee_Vault --once
```

---

## 🔄 Complete Workflow Example

### Scenario: Client Sends Email Requesting Invoice

1. **Gmail Watcher Detects Email**
   ```
   [Gmail] New email from client@example.com
   [Gmail] Subject: "Invoice Request"
   [Gmail] Creating action file...
   ```

2. **Action File Created**
   ```
   AI_Employee_Vault/Needs_Action/EMAIL_20260304_103000_Invoice_Request.md
   ```

3. **Orchestrator Processes**
   ```bash
   python orchestrator.py AI_Employee_Vault --once
   ```

4. **Qwen Code Creates Plan**
   ```
   AI_Employee_Vault/Plans/PLAN_invoice_20260304.md
   ```

5. **Invoice Created**
   ```
   AI_Employee_Vault/Invoices/INV-2026-002_Client.md
   ```

6. **Email Draft Created (HITL)**
   ```
   AI_Employee_Vault/Pending_Approval/APPROVE_EMAIL_Invoice_20260304.md
   ```

7. **Human Reviews and Approves**
   ```bash
   # Move file from Pending_Approval to Approved
   move Pending_Approval\APPROVE_EMAIL_*.md Approved\
   ```

8. **Orchestrator Sends Email**
   ```bash
   python orchestrator.py AI_Employee_Vault --once
   ```

9. **Task Completed**
   ```
   AI_Employee_Vault/Done/EMAIL_20260304_103000_Invoice_Request.md
   ```

---

## 📁 Folder Structure

```
Personal-AI-Employe-FTEs/
├── .env                          # Your credentials (create this)
├── .env.example                  # Template
├── credentials.json              # Gmail OAuth (already exists)
├── scripts/
│   ├── gmail_watcher.py         # Gmail monitoring
│   ├── linkedin_poster.py       # LinkedIn posting
│   ├── filesystem_watcher.py    # File monitoring (Bronze)
│   ├── orchestrator.py          # Task processor (Qwen Code)
│   └── base_watcher.py          # Base class
├── AI_Employee_Vault/
│   ├── Inbox/                   # Drop files here
│   ├── Needs_Action/            # Pending tasks
│   ├── Pending_Approval/        # Awaiting human approval
│   ├── Approved/                # Approved for action
│   ├── Done/                    # Completed tasks
│   ├── Plans/                   # Qwen Code plans
│   ├── Invoices/                # Generated invoices
│   ├── Logs/                    # Activity logs
│   ├── Dashboard.md             # Status dashboard
│   ├── Company_Handbook.md      # Rules
│   └── Business_Goals.md        # Objectives
└── SILVER_TIER_SETUP.md         # This file
```

---

## 🔧 Troubleshooting

### Gmail Watcher Issues

**Problem:** `Token file not found`
```bash
# Solution: Run authentication
python gmail_watcher.py --auth
```

**Problem:** `credentials.json not found`
```
# Verify file exists:
dir credentials.json

# Should be in project root:
C:\Users\Hp\Documents\GitHub\Personal-AI-Employe-FTEs\credentials.json
```

**Problem:** `Gmail API error: 403`
```
# Gmail API not enabled
# Go to Google Cloud Console and enable Gmail API
```

### LinkedIn Poster Issues

**Problem:** `LinkedIn credentials not set`
```bash
# Create .env file with credentials
notepad .env

# Add:
LINKEDIN_EMAIL=your@email.com
LINKEDIN_PASSWORD=your_password
```

**Problem:** `Login fails`
```
# LinkedIn may have detected automation
# Try manual login in browser, then run:
python linkedin_poster.py --login
```

**Problem:** `Post doesn't publish`
```
# LinkedIn UI may have changed
# Check browser is visible during posting
# Review Logs/linkedin_YYYY-MM-DD.log for details
```

### Orchestrator Issues

**Problem:** `Qwen Code not available`
```
# Install Qwen Code:
npm install -g @anthropic/claude-code

# Or check it's in PATH:
qwen --version
```

---

## 📊 Testing Checklist

### Gmail Watcher
- [ ] Authentication successful
- [ ] Can check for new messages
- [ ] Creates action files in Needs_Action/
- [ ] No duplicate processing
- [ ] Logs activity

### LinkedIn Poster
- [ ] Login successful
- [ ] Session saved
- [ ] Can create approval request
- [ ] Can publish post after approval
- [ ] Moves files correctly

### Orchestrator
- [ ] Qwen Code connected
- [ ] Processes Needs_Action items
- [ ] Creates plans
- [ ] Updates Dashboard
- [ ] Moves completed tasks to Done/

---

## 🔐 Security Notes

1. **Never commit `.env` file** - Contains credentials
2. **Never commit `token.json`** - Gmail OAuth token
3. **Never commit `.linkedin_session/`** - LinkedIn session
4. **Keep `credentials.json` private** - Gmail OAuth credentials

Add to `.gitignore`:
```
.env
*.token.json
.linkedin_session/
__pycache__/
*.log
```

---

## 📈 Next Steps

After Silver Tier is working:

1. **Set up scheduling** - Run watchers automatically
2. **Add WhatsApp Watcher** - Monitor WhatsApp messages
3. **Add Email MCP Server** - Send emails via MCP
4. **Weekly CEO Briefing** - Automated business reports

---

## 📚 Resources

- [Hackathon Document](./Personal%20AI%20Employee%20Hackathon%200_%20Building%20Autonomous%20FTEs%20in%202026.md)
- [Gmail API Docs](https://developers.google.com/gmail/api)
- [Playwright Docs](https://playwright.dev/python/)
- [Wednesday Research Meetings](https://us06web.zoom.us/j/87188707642?pwd=a9XloCsinvn1JzICbPc2YGUvWTbOTr.1)

---

*Silver Tier Setup Guide - AI Employee v0.2*
