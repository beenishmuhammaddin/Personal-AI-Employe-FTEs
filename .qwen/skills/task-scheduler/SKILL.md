---
name: task-scheduler
description: |
  Schedule automated tasks for AI Employee using system schedulers.
  Supports Windows Task Scheduler, macOS cron/launchd, and Linux cron/systemd.
  Enables scheduled briefings, regular watcher runs, and periodic audits.
---

# Task Scheduler Skill

Schedule AI Employee tasks to run automatically at specified times.

## Overview

The Task Scheduler skill enables:

- **Daily Briefings**: CEO briefing every morning at 8 AM
- **Watcher Runs**: Continuous monitoring via scheduled checks
- **Weekly Audits**: Business audit every Sunday
- **Monthly Reports**: Financial reports on 1st of each month
- **Custom Tasks**: Any Python script on a schedule

## Supported Platforms

| Platform | Scheduler | Setup Time |
|----------|-----------|------------|
| Windows | Task Scheduler | 5 minutes |
| macOS | cron or launchd | 5 minutes |
| Linux | cron or systemd | 5 minutes |

---

## Windows: Task Scheduler

### Step 1: Create Basic Task

```powershell
# Open Task Scheduler
taskschd.msc

# Or use command line
schtasks /Create /TN "AI Employee - Daily Briefing" /TR "python C:\Users\Hp\Documents\GitHub\Personal-AI-Employe-FTEs\scripts\orchestrator.py C:\Users\Hp\Documents\GitHub\Personal-AI-Employe-FTEs\AI_Employee_Vault --once" /SC DAILY /ST 08:00 /RL HIGHEST
```

### Step 2: Configure Task Properties

1. **General Tab**
   - Name: `AI Employee - Daily Briefing`
   - Description: `Generate daily CEO briefing`
   - Security option: `Run whether user is logged on or not`
   - Check: `Run with highest privileges`

2. **Triggers Tab**
   - New: `Daily at 8:00 AM`
   - Advanced: `Repeat task every 1 hour for 1 day` (for continuous operation)

3. **Actions Tab**
   - Program/script: `python`
   - Add arguments: `C:\path\to\orchestrator.py C:\path\to\vault --once`
   - Start in: `C:\path\to\scripts`

4. **Conditions Tab**
   - Uncheck: `Start only if computer is on AC power`
   - Check: `Wake computer to run this task`

5. **Settings Tab**
   - Check: `Allow task to be run on demand`
   - Check: `Run task as soon as possible after scheduled start`
   - Check: `Restart every 1 minute` if fails

### Step 3: Test Task

```powershell
# Run task immediately
schtasks /Run /TN "AI Employee - Daily Briefing"

# Check status
schtasks /Query /TN "AI Employee - Daily Briefing"

# View history
Get-ScheduledTask -TaskName "AI Employee - Daily Briefing" | Get-ScheduledTaskInfo
```

### Scheduled Tasks Examples

```powershell
# Daily Briefing at 8 AM
schtasks /Create /TN "AI Employee - Daily Briefing" ^
  /TR "python C:\path\to\orchestrator.py C:\path\to\vault --once" ^
  /SC DAILY /ST 08:00 /RL HIGHEST /F

# Hourly Orchestrator Run
schtasks /Create /TN "AI Employee - Orchestrator" ^
  /TR "python C:\path\to\orchestrator.py C:\path\to\vault --interval 60" ^
  /SC HOURLY /RL HIGHEST /F

# Weekly Audit (Sunday 10 PM)
schtasks /Create /TN "AI Employee - Weekly Audit" ^
  /TR "python C:\path\to\weekly_audit.py C:\path\to\vault" ^
  /SC WEEKLY /D SUN /ST 22:00 /RL HIGHEST /F

# Monthly Report (1st of month at 9 AM)
schtasks /Create /TN "AI Employee - Monthly Report" ^
  /TR "python C:\path\to\monthly_report.py C:\path\to\vault" ^
  /SC MONTHLY /MO 1 /ST 09:00 /RL HIGHEST /F
```

---

## macOS / Linux: cron

### Step 1: Edit Crontab

```bash
# Edit crontab
crontab -e

# Add scheduled tasks (examples below)
```

### Step 2: Add Cron Jobs

```bash
# Daily Briefing at 8 AM
0 8 * * * cd /path/to/scripts && python3 orchestrator.py /path/to/vault --once

# Hourly Orchestrator Run
0 * * * * cd /path/to/scripts && python3 orchestrator.py /path/to/vault --once

# Every 30 minutes
*/30 * * * * cd /path/to/scripts && python3 orchestrator.py /path/to/vault --once

# Weekly Audit (Sunday 10 PM)
0 22 * * 0 cd /path/to/scripts && python3 weekly_audit.py /path/to/vault

# Monthly Report (1st of month at 9 AM)
0 9 1 * * cd /path/to/scripts && python3 monthly_report.py /path/to/vault
```

### Cron Format Reference

```
* * * * * command
│ │ │ │ │
│ │ │ │ └─ Day of week (0-7, Sunday=0 or 7)
│ │ │ └─── Month (1-12)
│ │ └───── Day of month (1-31)
│ └─────── Hour (0-23)
└───────── Minute (0-59)
```

### Step 3: Manage Cron Jobs

```bash
# List current cron jobs
crontab -l

# Remove all cron jobs
crontab -r

# Backup cron jobs
crontab -l > backup.txt

# Restore from backup
crontab backup.txt
```

---

## macOS: launchd (Alternative to cron)

### Step 1: Create Launch Agent

Create `~/Library/LaunchAgents/com.aiemployee.orchestrator.plist`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.aiemployee.orchestrator</string>
    
    <key>ProgramArguments</key>
    <array>
        <string>/usr/bin/python3</string>
        <string>/path/to/orchestrator.py</string>
        <string>/path/to/vault</string>
        <string>--once</string>
    </array>
    
    <key>WorkingDirectory</key>
    <string>/path/to/scripts</string>
    
    <key>StartCalendarInterval</key>
    <dict>
        <key>Hour</key>
        <integer>8</integer>
        <key>Minute</key>
        <integer>0</integer>
    </dict>
    
    <key>RunAtLoad</key>
    <true/>
    
    <key>StandardOutPath</key>
    <string>/tmp/aiemployee_orchestrator.log</string>
    
    <key>StandardErrorPath</key>
    <string>/tmp/aiemployee_orchestrator_error.log</string>
</dict>
</plist>
```

### Step 2: Load Launch Agent

```bash
# Load the agent
launchctl load ~/Library/LaunchAgents/com.aiemployee.orchestrator.plist

# Unload
launchctl unload ~/Library/LaunchAgents/com.aiemployee.orchestrator.plist

# Check status
launchctl list | grep aiemployee
```

---

## Linux: systemd Timer (Alternative to cron)

### Step 1: Create Service File

Create `/etc/systemd/system/aiemployee-orchestrator.service`:

```ini
[Unit]
Description=AI Employee Orchestrator
After=network.target

[Service]
Type=oneshot
User=youruser
WorkingDirectory=/path/to/scripts
ExecStart=/usr/bin/python3 /path/to/orchestrator.py /path/to/vault --once
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
```

### Step 2: Create Timer File

Create `/etc/systemd/system/aiemployee-orchestrator.timer`:

```ini
[Unit]
Description=Run AI Employee Orchestrator every hour
Requires=aiemployee-orchestrator.service

[Timer]
OnCalendar=hourly
Persistent=true

[Install]
WantedBy=timers.target
```

### Step 3: Enable Timer

```bash
# Reload systemd
sudo systemctl daemon-reload

# Enable and start timer
sudo systemctl enable --now aiemployee-orchestrator.timer

# Check status
sudo systemctl list-timers | grep aiemployee

# View logs
journalctl -u aiemployee-orchestrator.service
```

---

## Scheduled Task Examples

### Daily CEO Briefing

**Schedule:** Every day at 8:00 AM

**Script:** `daily_briefing.py`

```python
#!/usr/bin/env python3
"""Generate daily CEO briefing."""

from pathlib import Path
from datetime import datetime

vault = Path('/path/to/vault')
briefings = vault / 'Briefings'
briefings.mkdir(exist_ok=True)

today = datetime.now().strftime('%Y-%m-%d')
briefing_file = briefings / f'{today}_Daily_Briefing.md'

content = f'''---
generated: {datetime.now().isoformat()}
type: daily_briefing
---

# Daily CEO Briefing - {today}

## Summary

*AI-generated summary of today's priorities*

## Pending Items

*List from Needs_Action folder*

## Today's Goals

*From Business_Goals.md*

---

*Generated by AI Employee*
'''

briefing_file.write_text(content)
```

### Weekly Business Audit

**Schedule:** Every Sunday at 10:00 PM

**Script:** `weekly_audit.py`

```python
#!/usr/bin/env python3
"""Generate weekly business audit."""

import json
from pathlib import Path
from datetime import datetime, timedelta

vault = Path('/path/to/vault')
briefings = vault / 'Briefings'

# Calculate date range
today = datetime.now()
week_ago = today - timedelta(days=7)

# Count completed tasks
done_folder = vault / 'Done'
completed_this_week = [
    f for f in done_folder.glob('*.md')
    if datetime.fromtimestamp(f.stat().st_mtime) > week_ago
]

briefing_file = briefings / f'{today.strftime("%Y-%m-%d")}_Weekly_Audit.md'

content = f'''---
generated: {today.isoformat()}
type: weekly_audit
period: {week_ago.strftime("%Y-%m-%d")} to {today.strftime("%Y-%m-%d")}
---

# Weekly Business Audit

## Completed Tasks This Week

Total: {len(completed_this_week)} tasks

## Revenue

*Sum from Accounting folder*

## Bottlenecks

*Tasks that took longer than expected*

## Recommendations

*AI-generated suggestions*

---

*Generated by AI Employee*
'''

briefing_file.write_text(content)
```

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Task doesn't run | Check scheduler logs, verify Python path |
| Permission errors | Run with elevated privileges |
| Python not found | Use absolute path to Python executable |
| Script fails | Check working directory, add error logging |
| No output | Configure stdout/stderr logging |

## Verification Commands

### Windows
```powershell
# List all AI Employee tasks
schtasks /Query | findstr "AI Employee"

# Export task to XML
schtasks /Query /TN "AI Employee - Daily Briefing" /XML > task.xml
```

### macOS / Linux
```bash
# List cron jobs
crontab -l

# Check cron logs (macOS)
log show --predicate 'process == "cron"' --last 1h

# Check cron logs (Linux)
grep CRON /var/log/syslog | tail -20
```

---

*Part of AI Employee Silver Tier - Task Scheduling*
