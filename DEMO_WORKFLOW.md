# 🎬 End-to-End Demo Workflow

**Complete walkthrough for hackathon demo showing all features working together**

---

## 📋 Scenario: Client Invoice Request

A client sends an email requesting an invoice. The AI Employee should:
1. Detect the email
2. Create an invoice
3. Send it via email
4. Post about the new client on LinkedIn
5. Log everything
6. Include in weekly briefing

---

## 🎯 Demo Steps

### Step 1: Setup (Before Recording)

```bash
# Ensure all services are ready
cd C:\Users\Hp\Documents\GitHub\Personal-AI-Employe-FTEs\scripts

# Verify Gmail authenticated
python gmail_watcher.py ..\AI_Employee_Vault --once

# Verify LinkedIn logged in
python linkedin_integration.py ..\AI_Employee_Vault --check-messages
```

---

### Step 2: Create Test Email (2 minutes)

**Action:** Create a test email file in Inbox

```bash
cd C:\Users\Hp\Documents\GitHub\Personal-AI-Employe-FTEs\AI_Employee_Vault\Inbox

# Create test email
notepad email_invoice_request.txt
```

**Content:**
```
From: John Smith (john.smith@example.com)
Subject: Invoice Request - Website Project
Date: March 4, 2026

Hi,

I need an invoice for the website redesign project completed last week.

Project: Website Redesign
Amount: $2,500
Due: Net 15 days

Please send to my email.

Thanks,
John Smith
```

**Say:**
> "Let's simulate a client requesting an invoice. I'm dropping this email file into the Inbox folder."

---

### Step 3: Gmail Watcher Detection (2 minutes)

**Action:** Run Gmail Watcher (or File System Watcher)

```bash
cd C:\Users\Hp\Documents\GitHub\Personal-AI-Employe-FTEs\scripts

# Run file system watcher
python filesystem_watcher.py ..\AI_Employee_Vault --once

# Show created action file
cd ..\AI_Employee_Vault\Needs_Action
dir FILE_DROP_*.md
type FILE_DROP_*.md
```

**Say:**
> "The File System Watcher detected the new file and created an action file in Needs_Action. Now the Orchestrator will process this with Qwen Code."

---

### Step 4: Orchestrator Processing (3 minutes)

**Action:** Run Orchestrator

```bash
cd ..\scripts

# Process with Qwen Code
python orchestrator.py ..\AI_Employee_Vault --once

# Show created plan
cd ..\AI_Employee_Vault\Plans
dir MANUAL_PLAN_*.md
type MANUAL_PLAN_*.md
```

**Say:**
> "The Orchestrator invoked Qwen Code to analyze the task. Qwen created a plan in the Plans folder. For this invoice request, it would typically:
> 1. Create an invoice
> 2. Create email draft
> 3. Both require human approval via HITL workflow"

---

### Step 5: Create Invoice (2 minutes)

**Action:** Show invoice creation (manual or via Odoo MCP if configured)

```bash
cd ..\AI_Employee_Vault\Invoices

# Create invoice file
notepad INV-2026-003_John_Smith.md
```

**Content:**
```markdown
---
invoice_number: INV-2026-003
client: John Smith
client_email: john.smith@example.com
project: Website Redesign
amount: 2500.00
issued: 2026-03-04
due_date: 2026-03-19
status: pending
---

# Invoice

**Invoice Number:** INV-2026-003  
**Date:** March 4, 2026  
**Due Date:** March 19, 2026  

## Bill To

John Smith  
Email: john.smith@example.com

## Services

| Description | Amount |
|-------------|--------|
| Website Redesign | $2,500.00 |

**Total Due: $2,500.00**
```

**Say:**
> "The invoice is created in the Invoices folder. In a production setup with Odoo, this would be created via the Odoo MCP server."

---

### Step 6: HITL Approval Workflow (3 minutes)

**Action:** Show approval request and approval process

```bash
cd ..\scripts

# Create LinkedIn post approval request
python linkedin_poster.py --post "🎉 Welcomed new client John Smith for Website Redesign project! #WebDesign #NewBusiness" --vault ..\AI_Employee_Vault

# Show pending approval
cd ..\AI_Employee_Vault\Pending_Approval
dir LINKEDIN_POST_*.md
```

**Say:**
> "All LinkedIn posts require human approval. The post is created in Pending_Approval folder. Let me review it and approve by moving to Approved folder."

**Action:** Move file to Approved

```bash
# Approve the post
move LINKEDIN_POST_*.md ..\Approved\

# Process approved posts
cd ..\scripts
python linkedin_poster.py --approve --vault ..\AI_Employee_Vault

# Show completed
cd ..\AI_Employee_Vault\Done
dir LINKEDIN_POST_*.md
```

**Say:**
> "After human approval, the post is published to LinkedIn and the task is moved to Done folder."

---

### Step 7: Weekly Briefing Generation (3 minutes)

**Action:** Generate weekly briefing

```bash
cd ..\scripts

# Generate briefing
python weekly_briefing.py ..\AI_Employee_Vault

# Show generated briefing
cd ..\AI_Employee_Vault\Briefings
dir *_Weekly_Briefing.md
type 2026-03-04_Weekly_Briefing.md
```

**Say:**
> "The Weekly CEO Briefing analyzes all completed tasks, calculates revenue, and generates insights. As you can see, it includes:
> - Revenue this week: $2,500 from the new invoice
> - Tasks completed: Shows the invoice workflow
> - Suggestions: Follow up with client, schedule project kickoff"

---

### Step 8: Dashboard Update (2 minutes)

**Action:** Show updated Dashboard

```bash
cd ..\AI_Employee_Vault
type Dashboard.md
```

**Say:**
> "The Dashboard is automatically updated with current status. You can see pending items, completed tasks, and recent activity."

---

### Step 9: Audit Logs (2 minutes)

**Action:** Show comprehensive logging

```bash
cd ..\AI_Employee_Vault\Logs
dir *.log

# Show orchestrator log
type orchestrator_2026-03-04.log

# Show LinkedIn log
type linkedin_2026-03-04.log
```

**Say:**
> "All actions are logged for audit purposes. Each log includes timestamp, action type, and result. This ensures full transparency and traceability."

---

### Step 10: Agent Skills Overview (2 minutes)

**Action:** Show all 14 agent skills

```bash
cd C:\Users\Hp\Documents\GitHub\Personal-AI-Employe-FTEs\.qwen\skills
dir /B /S SKILL.md
```

**Say:**
> "All functionality is implemented as Agent Skills. I have 14 skills total:
> - 2 Bronze tier (browsing, file system)
> - 7 Silver tier (Gmail, LinkedIn, email MCP, HITL, scheduler)
> - 5 Gold tier (Odoo MCP, weekly briefing, Ralph Wiggum, LinkedIn MCP)
>
> Each skill includes documentation, usage examples, and integration guides."

---

## 🎬 Recording Tips

### Before Recording

1. **Clean up desktop** - Close unnecessary apps
2. **Set terminal theme** - High contrast for visibility
3. **Increase font size** - Make text readable
4. **Test audio** - Clear microphone
5. **Close notifications** - Enable Do Not Disturb

### During Recording

1. **Speak clearly** - Explain each step
2. **Pause between steps** - Let viewers catch up
3. **Show file paths** - Point to terminal
4. **Highlight key moments** - "Notice this..."
5. **Stay on time** - 5-10 minutes total

### After Recording

1. **Edit if needed** - Cut long pauses
2. **Add captions** - YouTube auto-captions
3. **Check audio levels** - Normalize volume
4. **Add timestamps** - In video description
5. **Upload to YouTube** - Unlisted or public

---

## 📊 Demo Checklist

**Before submitting video:**

- [ ] Repository URL shown
- [ ] Architecture explained
- [ ] Gmail integration demonstrated
- [ ] LinkedIn post created and approved
- [ ] Weekly briefing generated
- [ ] Ralph Wiggum loop shown
- [ ] Agent Skills folder displayed
- [ ] Test results mentioned (52/52)
- [ ] Gold Tier declared
- [ ] Audio is clear
- [ ] Video is 5-10 minutes
- [ ] All links in description

---

## 🎯 Demo Script Summary

| Time | Section | Key Points |
|------|---------|------------|
| 0:00-1:00 | Intro | Project name, tier, features |
| 1:00-2:00 | Architecture | Diagram, components |
| 2:00-3:30 | Gmail | Email detection, action files |
| 3:30-5:00 | LinkedIn | Post creation, HITL approval |
| 5:00-6:30 | Briefing | Weekly report generation |
| 6:30-8:00 | Ralph Wiggum | Persistence loop |
| 8:00-9:00 | Skills | 14 agent skills overview |
| 9:00-10:00 | Conclusion | Summary, thank you |

---

## 🏆 Final Submission

**After recording:**

1. Upload to YouTube (unlisted or public)
2. Copy video URL
3. Fill submission form: https://forms.gle/JR9T1SJq5rmQyGkGA
4. Include in README.md
5. Share in hackathon channels

---

**Good luck with your demo! 🎬**

*AI Employee v0.3 (Gold Tier) - Demo Ready*
