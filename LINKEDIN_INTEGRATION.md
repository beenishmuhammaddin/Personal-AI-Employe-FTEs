# 🔗 LinkedIn Integration - Complete Guide

**Full LinkedIn automation for AI Employee with posts, messages, and engagement tracking**

---

## 📋 What's Included

| Component | Purpose | Location |
|-----------|---------|----------|
| **LinkedIn Poster** | Create posts with HITL approval | `scripts/linkedin_poster.py` |
| **LinkedIn Watcher** | Monitor messages & notifications | `scripts/linkedin_watcher.py` |
| **LinkedIn MCP Server** | Full MCP integration | `.qwen/skills/linkedin-mcp-server/` |
| **LinkedIn Integration** | Unified API module | `scripts/linkedin_integration.py` |

---

## 🚀 Quick Start

### Step 1: Set Up Credentials

Create `.env` file in project root:

```bash
LINKEDIN_EMAIL=your@email.com
LINKEDIN_PASSWORD=your_password
VAULT_PATH=C:/Users/Hp/Documents/GitHub/Personal-AI-Employe-FTEs/AI_Employee_Vault
```

### Step 2: Login to LinkedIn

```bash
cd scripts

# Login (first time only, saves session)
python linkedin_integration.py ..\AI_Employee_Vault --login

# Or use individual components
python linkedin_poster.py --login --vault ..\AI_Employee_Vault
```

### Step 3: Use LinkedIn Integration

```bash
# Check for new messages
python linkedin_integration.py ..\AI_Employee_Vault --check-messages

# Process approved posts
python linkedin_integration.py ..\AI_Employee_Vault --process-posts

# View engagement stats
python linkedin_integration.py ..\AI_Employee_Vault --stats
```

---

## 📊 Features

### 1. LinkedIn Poster

**Create posts with human-in-the-loop approval:**

```bash
# Create post (requires approval)
python linkedin_poster.py --post "🚀 Excited to announce our new AI Employee service! #AI #Automation" --vault ..\AI_Employee_Vault

# List pending posts
python linkedin_poster.py --list-pending --vault ..\AI_Employee_Vault

# Approve and publish
python linkedin_poster.py --approve --vault ..\AI_Employee_Vault
```

**Workflow:**
```
1. Create post → Pending_Approval/LINKEDIN_POST_*.md
2. Human reviews file
3. Move to Approved/
4. Run --approve → Post published
5. File moved to Done/
```

### 2. LinkedIn Watcher

**Monitor messages for important keywords:**

```bash
# Run continuously (checks every 5 minutes)
python linkedin_watcher.py ..\AI_Employee_Vault

# One-time check
python linkedin_watcher.py ..\AI_Employee_Vault --once
```

**Detected keywords:**
- urgent, asap, opportunity, job, interview, hiring, project, freelance

**Creates action files in:** `Needs_Action/LINKEDIN_MSG_*.md`

### 3. LinkedIn MCP Server

**Full MCP integration for Qwen Code:**

```javascript
// MCP call to create post
await mcp.callTool('create_post', {
  content: "🚀 New AI Employee feature released! #AI",
  image_path: "/path/to/image.png"
});

// MCP call to send message
await mcp.callTool('send_message', {
  recipient_name: "John Smith",
  message: "Hi John, thanks for your interest! Let's schedule a call."
});

// MCP call to get messages
await mcp.callTool('get_messages', {
  limit: 5,
  unread_only: true
});
```

**Configure in** `~/.config/qwen-code/mcp.json`:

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

### 4. LinkedIn Integration Module

**Unified API for all LinkedIn operations:**

```python
from linkedin_integration import LinkedInIntegration

linkedin = LinkedInIntegration(vault_path)

# Login
linkedin.login()

# Create post with approval
linkedin.create_post("Post content", require_approval=True)

# Check and process messages
linkedin.process_messages()

# Get engagement stats
stats = linkedin.get_engagement_stats()
print(stats)
```

---

## 🔄 Complete Workflow Examples

### Workflow 1: LinkedIn Lead Capture

```
1. LinkedIn message arrives: "Interested in your services"
   ↓
2. LinkedIn Watcher detects keyword "interested"
   ↓
3. Creates action file: Needs_Action/LINKEDIN_MSG_*.md
   ↓
4. Orchestrator processes with Qwen Code
   ↓
5. Qwen drafts response
   ↓
6. Creates approval request: Pending_Approval/LINKEDIN_MESSAGE_*.md
   ↓
7. Human reviews and moves to Approved/
   ↓
8. LinkedIn Integration sends message
   ↓
9. Task moved to Done/
```

### Workflow 2: Automated Posting

```
1. AI Employee decides to post update
   ↓
2. Creates post content
   ↓
3. Creates approval request: Pending_Approval/LINKEDIN_POST_*.md
   ↓
4. Human reviews content
   ↓
5. Moves to Approved/
   ↓
6. LinkedIn Poster publishes post
   ↓
7. Logs engagement metrics
   ↓
8. File moved to Done/
```

---

## 📁 Folder Structure

```
AI_Employee_Vault/
├── Needs_Action/
│   ├── LINKEDIN_MSG_20260304_103000_John_Smith.md
│   └── LINKEDIN_POST_20260304_110000.md
├── Pending_Approval/
│   ├── LINKEDIN_POST_20260304_120000.md
│   └── LINKEDIN_MESSAGE_20260304_130000.md
├── Approved/
│   └── (posts/messages ready to publish)
├── Done/
│   ├── LINKEDIN_POST_*.md
│   └── LINKEDIN_MSG_*.md
├── Logs/
│   ├── linkedin_2026-03-04.log
│   └── linkedin_integration_2026-03-04.log
└── .linkedin_session/
    └── (saved browser session)
```

---

## 🛠️ Troubleshooting

### Login Issues

**Problem:** Credentials not working
```bash
# Check .env file
type .env

# Verify credentials are correct
LINKEDIN_EMAIL=correct@email.com
LINKEDIN_PASSWORD=correct_password

# Clear session and re-login
python linkedin_integration.py ..\AI_Employee_Vault --login
```

**Problem:** 2FA required
```
# Login manually in browser first
# Then run the login command
# Session will be saved for future use
```

### Posting Issues

**Problem:** Post doesn't publish
```bash
# Check if post is in Approved folder
dir AI_Employee_Vault\Approved\LINKEDIN_POST_*.md

# Process approved posts
python linkedin_poster.py --approve --vault ..\AI_Employee_Vault

# Check logs
type AI_Employee_Vault\Logs\linkedin_*.log
```

**Problem:** LinkedIn detects automation
```
# Reduce posting frequency
# Add random delays between actions
# Use human-like patterns
# Consider LinkedIn API for production
```

### Message Issues

**Problem:** Messages not detected
```bash
# Check keywords in linkedin_watcher.py
keywords = ['urgent', 'asap', 'opportunity', 'job', 'hiring', 'project']

# Run with debug logging
python linkedin_watcher.py ..\AI_Employee_Vault --once

# Check logs
type AI_Employee_Vault\Logs\linkedin_*.log
```

---

## 📊 Engagement Tracking

### View Stats

```bash
python linkedin_integration.py ..\AI_Employee_Vault --stats
```

**Example output:**
```
LinkedIn Engagement Stats:
  posts_created: 15
  messages_processed: 47
  pending_approval: 3
  last_updated: 2026-03-04T14:30:00
```

### Weekly Report

The Weekly CEO Briefing includes LinkedIn metrics:

```markdown
## Social Media Performance

### LinkedIn
- **Posts This Week:** 5
- **Engagement Rate:** 4.2%
- **New Connections:** 12
- **Messages Received:** 8
- **Lead Conversions:** 2
```

---

## 🔐 Security Best Practices

1. **Never commit credentials** - Keep `.env` private
2. **Use HITL approval** - Always approve before posting
3. **Rate limit actions** - Max 10-20 actions/day
4. **Monitor session** - Re-authenticate if expired
5. **Log everything** - Audit trail in Logs/

---

## 📈 Best Practices

### Posting

- **Frequency:** 3-5 posts per week
- **Timing:** Business hours (9 AM - 5 PM)
- **Content:** Mix of promotional, educational, personal
- **Hashtags:** 3-5 relevant hashtags
- **Length:** Under 1,300 characters

### Messaging

- **Response time:** Within 24 hours
- **Tone:** Professional but friendly
- **Personalization:** Reference their profile/post
- **Call-to-action:** Clear next step

### Engagement

- **Monitor daily:** Check messages/notifications
- **Respond promptly:** Same day if possible
- **Track metrics:** Posts, connections, conversions
- **Adjust strategy:** Based on engagement data

---

## 🎯 Integration with Other Systems

### Gmail + LinkedIn

```
Gmail receives inquiry → Create LinkedIn connection request
→ Send personalized message → Schedule call
```

### Odoo + LinkedIn

```
LinkedIn lead → Create Odoo opportunity
→ Track conversion → Log revenue source
```

### Weekly Briefing + LinkedIn

```
LinkedIn metrics → Weekly CEO Briefing
→ Analyze ROI → Adjust strategy
```

---

## 📚 API Reference

### LinkedInIntegration Class

```python
linkedin = LinkedInIntegration(vault_path)

# Authentication
linkedin.login()  # Returns bool

# Posts
linkedin.create_post(content, image_path=None, require_approval=True)
linkedin.process_approved_posts()  # Returns int

# Messages
linkedin.check_messages()  # Returns List[Dict]
linkedin.process_messages()  # Returns int

# Stats
linkedin.get_engagement_stats()  # Returns Dict
```

---

## 🚀 Next Steps

1. **Set up credentials** - Create `.env` file
2. **Login to LinkedIn** - Save session
3. **Test posting** - Create test post
4. **Test messaging** - Check messages
5. **Schedule automation** - Add to Task Scheduler
6. **Monitor engagement** - Review weekly stats

---

*LinkedIn Integration - AI Employee Gold Tier*
*Use responsibly and comply with LinkedIn Terms of Service*
