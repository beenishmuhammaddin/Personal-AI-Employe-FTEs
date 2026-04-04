# 🚀 Silver Tier - Quick Start Guide

**Your complete AI Employee with Gmail, LinkedIn monitoring and posting!**

---

## ✅ What's Included

| Component | Purpose | Status |
|-----------|---------|--------|
| **Gmail Watcher** | Monitor Gmail for important emails | ✅ Complete |
| **LinkedIn Poster** | Post to LinkedIn with approval | ✅ Complete |
| **LinkedIn Watcher** | Monitor LinkedIn messages/notifications | ✅ Complete |
| **File System Watcher** | Monitor file drops | ✅ Complete (Bronze) |
| **Orchestrator** | Process tasks with Qwen Code | ✅ Complete |
| **HITL Approval** | Safe approval workflow | ✅ Complete |

---

## 📁 Your Scripts

All scripts are in: `C:\Users\Hp\Documents\GitHub\Personal-AI-Employe-FTEs\scripts\`

| Script | Purpose |
|--------|---------|
| `gmail_watcher.py` | Monitor Gmail |
| `linkedin_poster.py` | Post to LinkedIn |
| `linkedin_watcher.py` | Monitor LinkedIn messages |
| `filesystem_watcher.py` | Monitor file drops |
| `orchestrator.py` | Process tasks with Qwen Code |
| `run_all.py` | Run everything together |

---

## 🔐 Configuration Files

| File | Location | Purpose |
|------|----------|---------|
| `credentials.json` | Project root | Gmail OAuth credentials |
| `token.json` | Project root | Your Gmail auth token |
| `.env` | Project root | LinkedIn credentials |

---

## ⚡ Quick Commands

### Run Everything (Recommended)

```bash
cd C:\Users\Hp\Documents\GitHub\Personal-AI-Employe-FTEs\scripts

# Run all watchers + orchestrator
python run_all.py ..\AI_Employee_Vault

# With LinkedIn watcher enabled
python run_all.py ..\AI_Employee_Vault --linkedin
```

### Run Individual Components

```bash
# Gmail Watcher (checks every 2 min)
python gmail_watcher.py ..\AI_Employee_Vault

# Gmail Watcher (one-time check)
python gmail_watcher.py ..\AI_Employee_Vault --once

# LinkedIn Poster (create post)
python linkedin_poster.py --post "Your post content" --vault ..\AI_Employee_Vault

# LinkedIn Watcher (checks every 5 min)
python linkedin_watcher.py ..\AI_Employee_Vault

# File System Watcher
python filesystem_watcher.py ..\AI_Employee_Vault

# Orchestrator (process tasks)
python orchestrator.py ..\AI_Employee_Vault --once
```

---

## 📋 First Time Setup

### 1. Gmail Authentication (Already Done! ✅)

Your `token.json` is already created and authenticated.

### 2. LinkedIn Setup

Create `.env` file in project root:

```bash
cd C:\Users\Hp\Documents\GitHub\Personal-AI-Employe-FTEs
notepad .env
```

Add your credentials:
```
LINKEDIN_EMAIL=your@email.com
LINKEDIN_PASSWORD=your_password
VAULT_PATH=C:/Users/Hp/Documents/GitHub/Personal-AI-Employe-FTEs/AI_Employee_Vault
```

Then login to LinkedIn:
```bash
cd scripts
python linkedin_poster.py --login
python linkedin_watcher.py --login
```

---

## 🔄 Complete Workflow Example

### Email → Action Flow

```
1. Client sends email: "Need invoice"
   ↓
2. Gmail Watcher detects → Creates action file
   ↓
3. Orchestrator processes with Qwen Code
   ↓
4. Creates invoice + email draft
   ↓
5. Human approves (move file to Approved/)
   ↓
6. Orchestrator sends email
   ↓
7. Task moved to Done/
```

### LinkedIn Message → Response

```
1. LinkedIn message: "Interested in your services"
   ↓
2. LinkedIn Watcher detects → Creates action file
   ↓
3. Orchestrator processes
   ↓
4. Creates draft response
   ↓
5. Human reviews and sends
   ↓
6. Task moved to Done/
```

---

## 📊 Folder Structure

```
AI_Employee_Vault/
├── Inbox/                    # Drop files here
├── Needs_Action/             # Pending tasks
│   ├── EMAIL_*.md           # From Gmail
│   ├── LINKEDIN_*.md        # From LinkedIn
│   └── FILE_DROP_*.md       # From File System
├── Pending_Approval/         # Awaiting approval
├── Approved/                 # Approved for action
├── Done/                     # Completed tasks
├── Plans/                    # Qwen Code plans
├── Invoices/                 # Generated invoices
├── Logs/                     # Activity logs
├── Dashboard.md              # Status dashboard
├── Company_Handbook.md       # Rules
└── Business_Goals.md         # Objectives
```

---

## 🧪 Test Your Setup

### Test Gmail Watcher
```bash
cd scripts
python gmail_watcher.py ..\AI_Employee_Vault --once
# Check: Logs/gmail_YYYY-MM-DD.log
# Check: Needs_Action/ for email action files
```

### Test LinkedIn Poster
```bash
python linkedin_poster.py --post "Test post from AI Employee! #SilverTier" --vault ..\AI_Employee_Vault
# Check: Pending_Approval/LINKEDIN_POST_*.md
# Move to Approved/ then run:
python linkedin_poster.py --approve --vault ..\AI_Employee_Vault
```

### Test LinkedIn Watcher
```bash
python linkedin_watcher.py ..\AI_Employee_Vault --once
# Check: Logs/linkedin_YYYY-MM-DD.log
# Check: Needs_Action/ for LinkedIn action files
```

### Test Orchestrator
```bash
python orchestrator.py ..\AI_Employee_Vault --once
# Check: Dashboard.md updated
# Check: Plans/ for new plans
```

---

## 🔧 Troubleshooting

### Gmail Watcher Issues

**Problem:** Token not found
```bash
# Re-authenticate
python gmail_watcher.py --auth
```

### LinkedIn Issues

**Problem:** Credentials not set
```bash
# Create .env file
notepad .env
# Add LINKEDIN_EMAIL and LINKEDIN_PASSWORD
```

**Problem:** Login fails
```bash
# Clear session and re-login
python linkedin_poster.py --logout
python linkedin_poster.py --login
```

### Qwen Code Issues

**Problem:** Qwen Code not available
```bash
# Check installation
qwen --version

# Install if needed
npm install -g @anthropic/claude-code
```

---

## 📈 Silver Tier Checklist

- [ ] Gmail authenticated (`token.json` exists)
- [ ] `.env` file created with LinkedIn credentials
- [ ] LinkedIn login successful
- [ ] Gmail Watcher runs without errors
- [ ] LinkedIn Poster creates approval requests
- [ ] LinkedIn Watcher monitors messages
- [ ] Orchestrator processes tasks
- [ ] Dashboard updates correctly

---

## 🎯 Next Steps

After Silver Tier is stable:

1. **Gold Tier:** Add WhatsApp Watcher
2. **Gold Tier:** Add Odoo Accounting integration
3. **Gold Tier:** Weekly CEO Briefing automation
4. **Platinum:** Deploy to cloud for 24/7 operation

---

## 📚 Documentation

| Document | Purpose |
|----------|---------|
| [SILVER_TIER_SETUP.md](./SILVER_TIER_SETUP.md) | Detailed setup guide |
| [SILVER_TIER_COMPLETE.md](./SILVER_TIER_COMPLETE.md) | Completion summary |
| [README.md](./README.md) | Project overview |
| [Hackathon Document](./Personal%20AI%20Employee%20Hackathon%200_%20Building%20Autonomous%20FTEs%20in%202026.md) | Full requirements |

---

## 🏆 Silver Tier Achievement

**Congratulations!** Your AI Employee can now:

- 📧 Monitor Gmail 24/7
- 💼 Post to LinkedIn automatically
- 💬 Monitor LinkedIn messages
- 📁 Monitor file system
- 🧠 Process tasks with Qwen Code
- ✅ Safe HITL approval workflow

**Estimated Time Saved:** 15-20 hours/week

---

*Silver Tier Quick Start - AI Employee v0.2 (Silver)*
*Built with Qwen Code - Local-first, Agent-driven, Human-in-the-loop*
