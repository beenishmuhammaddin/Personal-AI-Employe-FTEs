---
name: cloud-deployment
description: |
  Deploy AI Employee to cloud VM for 24/7 always-on operation.
  Includes health monitoring, auto-restart, and remote management.
  Supports Oracle Cloud Free Tier, AWS, and other cloud providers.
---

# Cloud Deployment Skill

Deploy AI Employee to cloud for 24/7 operation.

## Overview

Platinum Tier extends Gold Tier with:
- **24/7 Cloud Operation** - Always-on watchers and orchestrator
- **Work-Zone Specialization** - Cloud vs Local separation
- **Vault Sync** - Git-based synchronization
- **Cloud-Local Architecture** - Secure separation of duties

## Cloud Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      CLOUD VM (24/7)                        │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Cloud Agent                                          │  │
│  │  - Email triage & draft replies                       │  │
│  │  - Social post drafts/scheduling                      │  │
│  │  - Odoo accounting (draft-only)                       │  │
│  │  - All actions require Local approval                 │  │
│  └──────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Cloud Vault (Synced)                                 │  │
│  │  - /Needs_Action/cloud/                               │  │
│  │  - /Plans/cloud/                                      │  │
│  │  - /Updates/ (writes for Local)                       │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                          │
                    Git Sync (Vault)
                          │
┌─────────────────────────────────────────────────────────────┐
│                   LOCAL MACHINE (Secure)                    │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Local Agent                                          │  │
│  │  - Approvals (HITL)                                   │  │
│  │  - WhatsApp session                                   │  │
│  │  - Payments/banking                                   │  │
│  │  - Final send/post actions                            │  │
│  └──────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Local Vault (Master)                                 │  │
│  │  - /Needs_Action/local/                               │  │
│  │  - /Pending_Approval/                                 │  │
│  │  - /Approved/                                         │  │
│  │  - Secrets (.env, tokens, banking creds)              │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

## Work-Zone Specialization

### Cloud Owns (Draft Only)

| Action | Cloud | Local |
|--------|-------|-------|
| Email Triage | ✅ Read & draft | ❌ |
| Email Reply Drafts | ✅ Create draft | ✅ Approve & send |
| Social Post Drafts | ✅ Create draft | ✅ Approve & post |
| Social Scheduling | ✅ Schedule draft | ✅ Approve schedule |
| Odoo Actions | ✅ Draft invoices | ✅ Post invoices |
| Accounting | ✅ Categorize | ✅ Approve payments |

### Local Owns (Final Actions)

| Action | Cloud | Local |
|--------|-------|-------|
| Approvals | ❌ | ✅ All HITL |
| WhatsApp | ❌ | ✅ Full session |
| Payments | ❌ | ✅ All transactions |
| Banking | ❌ | ✅ All operations |
| Send Email | ❌ | ✅ Final send |
| Post Social | ❌ | ✅ Final post |

## Deployment Steps

### Step 1: Provision Cloud VM

**Oracle Cloud Free Tier:**
```bash
# 1. Sign up: https://www.oracle.com/cloud/free/
# 2. Create VM instance:
#    - Shape: VM.Standard.A1.Flex (Free tier)
#    - OS: Ubuntu 22.04
#    - Storage: 200GB (free tier max)
# 3. Configure security list:
#    - Allow SSH (port 22)
#    - Allow HTTPS (port 443) if running web services
```

**AWS Free Tier:**
```bash
# 1. Sign up: https://aws.amazon.com/free/
# 2. Launch EC2 instance:
#    - Type: t2.micro or t3.micro (free tier)
#    - OS: Ubuntu 22.04
#    - Storage: 30GB
```

### Step 2: Install Dependencies

```bash
# SSH to cloud VM
ssh -i your-key.pem ubuntu@your-vm-ip

# Update system
sudo apt update && sudo apt upgrade -y

# Install Python
sudo apt install python3 python3-pip python3-venv -y

# Install Node.js
curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
sudo apt install nodejs -y

# Install Playwright
pip3 install playwright
playwright install chromium

# Install PM2 (process manager)
sudo npm install -g pm2
```

### Step 3: Clone Repository

```bash
# Clone your repository
git clone https://github.com/your-username/Personal-AI-Employe-FTEs.git
cd Personal-AI-Employe-FTEs

# Create Python virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
cd scripts
pip install -r requirements.txt
```

### Step 4: Configure Cloud Environment

```bash
# Create cloud-specific .env
cd ..
cat > .env << EOF
# Cloud Configuration
ENVIRONMENT=cloud
VAULT_PATH=/home/ubuntu/Personal-AI-Employe-FTEs/AI_Employee_Vault

# Gmail (read-only for triage)
GMAIL_CLIENT_ID=your_client_id
GMAIL_CLIENT_SECRET=your_client_secret

# Odoo (draft-only)
ODOO_URL=http://localhost:8069
ODOO_DATABASE=your_db
ODOO_USERNAME=your@email.com
ODOO_API_KEY=your_api_key

# DO NOT store these on cloud:
# - LinkedIn password
# - WhatsApp session
# - Banking credentials
# - Payment tokens
EOF
```

### Step 5: Setup PM2 Process Manager

```bash
cd /home/ubuntu/Personal-AI-Employe-FTEs/scripts

# Create PM2 ecosystem file
cat > ecosystem.config.js << EOF
module.exports = {
  apps: [
    {
      name: 'gmail-watcher',
      script: 'gmail_watcher.py',
      args: '../AI_Employee_Vault --interval 120',
      interpreter: 'python3',
      cwd: '/home/ubuntu/Personal-AI-Employe-FTEs/scripts',
      autorestart: true,
      max_restarts: 5,
      min_uptime: '10s',
      env: {
        PYTHONUNBUFFERED: '1'
      }
    },
    {
      name: 'orchestrator',
      script: 'orchestrator.py',
      args: '../AI_Employee_Vault --interval 60',
      interpreter: 'python3',
      cwd: '/home/ubuntu/Personal-AI-Employe-FTEs/scripts',
      autorestart: true,
      max_restarts: 5,
      min_uptime: '10s',
      env: {
        PYTHONUNBUFFERED: '1'
      }
    },
    {
      name: 'health-monitor',
      script: 'health_monitor.py',
      args: '../AI_Employee_Vault',
      interpreter: 'python3',
      cwd: '/home/ubuntu/Personal-AI-Employe-FTEs/scripts',
      autorestart: true,
      env: {
        PYTHONUNBUFFERED: '1'
      }
    }
  ]
};
EOF

# Start all processes
pm2 start ecosystem.config.js

# Save PM2 configuration (auto-start on boot)
pm2 save

# Setup PM2 startup
pm2 startup
# Run the command it outputs
```

### Step 6: Setup Vault Sync (Git)

```bash
# Configure Git for vault sync
cd /home/ubuntu/Personal-AI-Employe-FTEs

# Create .gitignore for vault (exclude secrets)
cat > AI_Employee_Vault/.gitignore << EOF
# NEVER sync secrets
.env
*.token.json
credentials.json
.linkedin_session/
.gmail_session/
.whatsapp_session/
__pycache__/
*.log
.DS_Store
EOF

# Setup Git credentials
git config --global user.email "cloud-agent@example.com"
git config --global user.name "Cloud Agent"

# Initial commit
git add .
git commit -m "Initial cloud deployment"
git push origin main

# Setup auto-sync script
cat > scripts/sync_vault.sh << 'EOF'
#!/bin/bash
cd /home/ubuntu/Personal-AI-Employe-FTEs

# Pull latest changes
git pull origin main

# Add any new files from cloud agent
git add AI_Employee_Vault/Needs_Action/cloud/
git add AI_Employee_Vault/Plans/cloud/
git add AI_Employee_Vault/Updates/

# Commit and push
if ! git diff --cached --quiet; then
  git commit -m "Cloud agent updates $(date -Iseconds)"
  git push origin main
fi
EOF

chmod +x scripts/sync_vault.sh

# Add to crontab (sync every 5 minutes)
(crontab -l 2>/dev/null; echo "*/5 * * * * /home/ubuntu/Personal-AI-Employe-FTEs/scripts/sync_vault.sh") | crontab -
```

### Step 7: Setup Health Monitoring

```bash
cd scripts
cat > health_monitor.py << 'EOF'
#!/usr/bin/env python3
"""
Health Monitor for Cloud Deployment

Monitors all processes and sends alerts if issues detected.
"""

import subprocess
import smtplib
from datetime import datetime
from pathlib import Path

def check_process(name: str) -> bool:
    """Check if PM2 process is running."""
    result = subprocess.run(['pm2', 'describe', name], 
                          capture_output=True, text=True)
    return 'online' in result.stdout

def check_disk_space() -> bool:
    """Check available disk space."""
    result = subprocess.run(['df', '-h', '/'], 
                          capture_output=True, text=True)
    # Check if usage < 90%
    lines = result.stdout.strip().split('\n')
    if len(lines) > 1:
        usage = int(lines[1].split('%')[0].split()[-1])
        return usage < 90
    return False

def send_alert(subject: str, message: str):
    """Send email alert."""
    # Configure your SMTP settings
    pass

def main():
    issues = []
    
    # Check processes
    for process in ['gmail-watcher', 'orchestrator', 'health-monitor']:
        if not check_process(process):
            issues.append(f'Process {process} is not running')
    
    # Check disk space
    if not check_disk_space():
        issues.append('Disk space usage > 90%')
    
    # Send alerts if issues found
    if issues:
        alert = f"Cloud VM Health Alert\n\nIssues:\n" + '\n'.join(issues)
        send_alert('AI Employee Health Alert', alert)

if __name__ == '__main__':
    main()
EOF

# Add to PM2
pm2 start health_monitor.py --name health-monitor
pm2 save
```

### Step 8: Setup HTTPS (Optional but Recommended)

```bash
# Install Nginx
sudo apt install nginx -y

# Install Certbot for Let's Encrypt
sudo apt install certbot python3-certbot-nginx -y

# Get SSL certificate
sudo certbot --nginx -d your-domain.com

# Auto-renew certificate
sudo systemctl enable certbot.timer
```

---

## Security Rules

### What NEVER Syncs to Cloud

```bash
# .gitignore for vault sync
.env                          # Environment variables
*.token.json                  # OAuth tokens
credentials.json              # OAuth credentials
.linkedin_session/            # LinkedIn session
.whatsapp_session/            # WhatsApp session
.banking_session/             # Banking credentials
__pycache__/                  # Python cache
*.log                         # Log files
```

### What Syncs to Cloud

```bash
# Safe to sync
*.md                          # Markdown files
Dashboard.md                  # Status dashboard
Company_Handbook.md           # Rules (no secrets)
Business_Goals.md             # Objectives
Needs_Action/**/*.md          # Action files
Plans/**/*.md                 # Plans
Briefings/**/*.md             # Briefings
Updates/**/*.md               # Cloud→Local updates
```

---

## Cloud-Local Communication

### File-Based Protocol

**Cloud → Local (via /Updates/):**
```markdown
---
type: cloud_update
from: cloud-agent
timestamp: 2026-03-04T10:00:00Z
priority: normal
---

# Cloud Agent Update

## Email Triage
- Processed 15 emails
- 3 drafts created in /Pending_Approval/

## Social Media
- 2 post drafts scheduled
- Awaiting approval

## Action Required
Please review /Pending_Approval/ for items needing approval.
```

**Local → Cloud (via Git commit):**
```bash
# Local approves item
git commit -m "APPROVED: Email draft #123 by local-agent at 2026-03-04T11:00:00Z"
git push origin main
```

---

## Monitoring & Alerts

### Health Check Endpoint

```bash
# Setup health check script
cat > health_check.sh << 'EOF'
#!/bin/bash
echo "=== AI Employee Cloud Health ==="
echo "Time: $(date)"
echo ""
echo "Processes:"
pm2 list
echo ""
echo "Disk Usage:"
df -h /
echo ""
echo "Memory:"
free -h
echo ""
echo "Last Sync:"
cd /home/ubuntu/Personal-AI-Employe-FTEs
git log -1 --format="%ci %s"
EOF

chmod +x health_check.sh
```

### Alert Configuration

```python
# In health_monitor.py
ALERT_CONFIG = {
    'email': {
        'smtp_server': 'smtp.gmail.com',
        'smtp_port': 587,
        'from': 'cloud-alerts@example.com',
        'to': ['admin@example.com']
    },
    'thresholds': {
        'disk_usage_percent': 90,
        'memory_usage_percent': 95,
        'min_uptime_seconds': 60
    }
}
```

---

## Testing Cloud Deployment

### Pre-Deployment Checklist

- [ ] VM provisioned and accessible via SSH
- [ ] Python 3.10+ installed
- [ ] Node.js 20+ installed
- [ ] Playwright browsers installed
- [ ] Repository cloned
- [ ] Dependencies installed
- [ ] .env configured (cloud-safe values only)
- [ ] PM2 installed and configured
- [ ] Git sync script working
- [ ] Health monitor running
- [ ] HTTPS configured (if using domain)

### Post-Deployment Tests

```bash
# Test 1: Check all processes running
pm2 list

# Test 2: Check Git sync
./sync_vault.sh

# Test 3: Check health monitor
python3 health_monitor.py

# Test 4: Send test email (draft only)
python3 gmail_watcher.py ../AI_Employee_Vault --once

# Test 5: Check logs
pm2 logs --lines 50
```

---

## Cost Estimate

### Oracle Cloud Free Tier

| Resource | Cost |
|----------|------|
| 2x VMs (A1.Flex) | FREE |
| 24GB RAM total | FREE |
| 200GB storage | FREE |
| Network egress | FREE (10TB/month) |
| **Total** | **$0/month** |

### AWS Free Tier (12 months)

| Resource | Cost |
|----------|------|
| t2.micro EC2 | FREE (750 hrs/month) |
| 30GB EBS | FREE |
| Network | FREE (100GB/month) |
| **Total** | **$0/month** (first 12 months) |

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| PM2 processes not starting | Check `pm2 logs` for errors |
| Git sync failing | Check SSH keys, permissions |
| Health alerts not sending | Verify SMTP configuration |
| High disk usage | Clear old logs, increase storage |
| Process crashes | Check `min_uptime`, increase if too low |

---

*Part of AI Employee Platinum Tier - Cloud Deployment*
