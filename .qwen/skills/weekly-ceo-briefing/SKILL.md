---
name: weekly-ceo-briefing
description: |
  Automated Weekly CEO Briefing generator for AI Employee.
  Analyzes business metrics, completed tasks, revenue, and bottlenecks
  to generate comprehensive executive briefings every week.
  
  Generates actionable insights and proactive suggestions for business improvement.
---

# Weekly CEO Briefing Skill

Automated executive briefing generation for business insights.

## Overview

The Weekly CEO Briefing skill automatically:

1. **Analyzes completed tasks** from the past week
2. **Calculates revenue** from invoices and payments
3. **Identifies bottlenecks** and delays
4. **Generates proactive suggestions** for improvement
5. **Creates executive summary** for Monday morning review

## Prerequisites

- Silver Tier complete (Gmail, LinkedIn, File System watchers)
- Odoo Accounting or manual transaction tracking
- Qwen Code for reasoning and analysis

## Usage

### Generate Briefing Manually

```bash
cd scripts

# Generate weekly briefing
python weekly_briefing.py ..\AI_Employee_Vault

# Generate for specific date range
python weekly_briefing.py ..\AI_Employee_Vault --start 2026-03-01 --end 2026-03-07

# Generate daily briefing
python weekly_briefing.py ..\AI_Employee_Vault --daily
```

### Schedule Automatic Generation

**Windows Task Scheduler:**
```powershell
# Every Monday at 7 AM
schtasks /Create /TN "AI Employee - Weekly Briefing" ^
  /TR "python C:\path\to\weekly_briefing.py C:\path\to\vault" ^
  /SC WEEKLY /D MON /ST 07:00 /RL HIGHEST
```

**Linux/macOS cron:**
```bash
# Every Monday at 7 AM
0 7 * * 1 python /path/to/weekly_briefing.py /path/to/vault
```

## Briefing Sections

### 1. Executive Summary

High-level overview of the week:
- Revenue performance vs. target
- Key accomplishments
- Major issues or bottlenecks
- Overall business health score

### 2. Revenue Analysis

**Metrics tracked:**
- Total revenue this week
- Month-to-date (MTD) revenue
- Revenue vs. target
- Top clients by revenue
- Outstanding invoices

**Example:**
```markdown
## Revenue This Week

| Metric | Amount | Target | Variance |
|--------|--------|--------|----------|
| This Week | $4,250 | $3,500 | +$750 ✅ |
| MTD | $8,900 | $10,000 | -$1,100 ⚠️ |
| Invoices Sent | 5 | - | - |
| Invoices Paid | 3 | - | - |
| Outstanding | $3,200 | - | - |
```

### 3. Completed Tasks

**Analysis includes:**
- Total tasks completed
- Tasks by category (Email, LinkedIn, Files, etc.)
- Average completion time
- Tasks requiring human approval

**Example:**
```markdown
## Tasks Completed

- **Total:** 47 tasks
- **Email:** 23 tasks
- **LinkedIn:** 8 tasks
- **File Processing:** 12 tasks
- **Approvals:** 4 tasks

**Average completion time:** 2.3 hours
```

### 4. Bottlenecks Identified

**Detects:**
- Tasks taking longer than expected
- Pending approvals waiting too long
- Recurring issues
- Resource constraints

**Example:**
```markdown
## Bottlenecks

| Task | Expected | Actual | Delay |
|------|----------|--------|-------|
| Client B proposal | 2 days | 5 days | +3 days ⚠️ |
| Invoice approval | 1 day | 3 days | +2 days ⚠️ |
```

### 5. Proactive Suggestions

**AI-generated recommendations:**
- Cost optimization opportunities
- Process improvements
- Client follow-ups needed
- Subscription audits

**Example:**
```markdown
## Proactive Suggestions

### Cost Optimization
- **Notion**: No team activity in 45 days. Cost: $15/month.
  - [ACTION] Cancel subscription? Move to Pending_Approval

### Client Follow-ups
- **Client C**: Invoice #INV-003 is 15 days overdue
  - [ACTION] Send reminder email?

### Revenue Opportunities
- **Lead from LinkedIn**: Expressed interest but no follow-up
  - [ACTION] Schedule call this week?
```

### 6. Upcoming Deadlines

**Track:**
- Project due dates
- Invoice due dates
- Scheduled meetings
- Recurring tasks

**Example:**
```markdown
## Upcoming Deadlines

| Item | Due Date | Days Remaining | Priority |
|------|----------|----------------|----------|
| Project Alpha | Mar 15 | 8 days | 🔴 High |
| Invoice #005 | Mar 10 | 3 days | 🟡 Medium |
| Tax Filing | Mar 31 | 24 days | 🟢 Low |
```

## Integration with AI Employee

### Workflow

```
1. Scheduled trigger (Monday 7 AM)
   ↓
2. Weekly Briefing script runs
   ↓
3. Analyzes:
   - Done/ folder for completed tasks
   - Invoices/ for revenue data
   - Accounting/ for transactions
   - Logs/ for activity metrics
   ↓
4. Qwen Code generates insights
   ↓
5. Creates Briefings/YYYY-MM-DD_Weekly_Briefing.md
   ↓
6. Updates Dashboard.md with summary
   ↓
7. Creates action items in Needs_Action/
```

## Briefing Template

```markdown
---
generated: 2026-03-04T07:00:00Z
period: 2026-02-26 to 2026-03-04
type: weekly_briefing
week_number: 10
---

# Monday Morning CEO Briefing

## Week 10, 2026 (Feb 26 - Mar 4)

---

## Executive Summary

**Business Health Score:** 🟢 Good (8.2/10)

**Highlights:**
- Revenue 21% above target this week
- 47 tasks completed (highest this month)
- 2 new leads from LinkedIn
- 1 bottleneck identified

---

## Revenue

### This Week
- **Total:** $4,250
- **Target:** $3,500
- **Variance:** +$750 ✅

### Month-to-Date
- **Total:** $8,900
- **Target:** $10,000
- **Progress:** 89%
- **On Track:** Yes (need $1,100 more)

### Top Clients
1. Client A: $2,500
2. Client B: $1,200
3. Client C: $550

---

## Completed Tasks

**Total:** 47 tasks

| Category | Count | % of Total |
|----------|-------|------------|
| Email | 23 | 49% |
| LinkedIn | 8 | 17% |
| File Processing | 12 | 26% |
| Approvals | 4 | 8% |

**Productivity Score:** 🟢 Excellent

---

## Bottlenecks

| Issue | Impact | Recommendation |
|-------|--------|----------------|
| Invoice approval delay | Cash flow | Auto-approve < $100 |
| Client B response time | Relationship | Set up auto-reminder |

---

## Proactive Suggestions

### Immediate Actions
1. **Send reminder to Client C** - Invoice 15 days overdue
2. **Follow up with LinkedIn lead** - Showed interest last week
3. **Review Notion subscription** - No activity in 45 days

### Process Improvements
1. **Auto-approve small invoices** - Save 2 hours/week
2. **Template for common emails** - Reduce response time
3. **Weekly LinkedIn posting** - Generate more leads

---

## Upcoming Deadlines

| Item | Due Date | Priority | Status |
|------|----------|----------|--------|
| Project Alpha | Mar 15 | 🔴 High | In Progress |
| Invoice #005 | Mar 10 | 🟡 Medium | Pending |
| Monthly Report | Mar 31 | 🟢 Low | Not Started |

---

## Key Metrics Dashboard

| Metric | This Week | Last Week | Trend |
|--------|-----------|-----------|-------|
| Revenue | $4,250 | $3,800 | ⬆️ +12% |
| Tasks | 47 | 38 | ⬆️ +24% |
| Response Time | 2.3h | 3.1h | ⬇️ -26% |
| Satisfaction | 4.8/5 | 4.6/5 | ⬆️ +4% |

---

*Generated by AI Employee v0.3 (Gold Tier)*
*Next briefing: 2026-03-11*
```

## Example Implementation

```python
#!/usr/bin/env python3
"""
Weekly CEO Briefing Generator

Analyzes business metrics and generates executive briefing.
"""

from pathlib import Path
from datetime import datetime, timedelta
import json

class WeeklyBriefing:
    def __init__(self, vault_path: str):
        self.vault = Path(vault_path)
        self.briefings = self.vault / 'Briefings'
        self.done = self.vault / 'Done'
        self.invoices = self.vault / 'Invoices'
        self.accounting = self.vault / 'Accounting'
        
    def generate(self, start_date=None, end_date=None):
        """Generate weekly briefing."""
        if not end_date:
            end_date = datetime.now()
        if not start_date:
            start_date = end_date - timedelta(days=7)
        
        # Collect data
        completed_tasks = self._get_completed_tasks(start_date, end_date)
        revenue = self._calculate_revenue(start_date, end_date)
        bottlenecks = self._identify_bottlenecks()
        suggestions = self._generate_suggestions()
        
        # Generate briefing
        briefing = self._create_briefing(
            start_date, end_date,
            completed_tasks, revenue,
            bottlenecks, suggestions
        )
        
        # Save
        filename = f'{end_date.strftime("%Y-%m-%d")}_Weekly_Briefing.md'
        (self.briefings / filename).write_text(briefing)
        
        # Update dashboard
        self._update_dashboard(briefing)
        
        return briefing
    
    def _get_completed_tasks(self, start, end):
        """Get tasks completed in date range."""
        tasks = []
        for f in self.done.glob('*.md'):
            mtime = datetime.fromtimestamp(f.stat().st_mtime)
            if start <= mtime <= end:
                tasks.append({
                    'file': f.name,
                    'completed': mtime,
                    'type': self._get_task_type(f)
                })
        return tasks
    
    def _calculate_revenue(self, start, end):
        """Calculate revenue from invoices."""
        total = 0
        invoices = []
        for f in self.invoices.glob('*.md'):
            content = f.read_text()
            # Parse amount from frontmatter
            # Implementation depends on invoice format
            if 'amount:' in content:
                # Extract and sum
                pass
        return {'total': total, 'invoices': invoices}
    
    def _identify_bottlenecks(self):
        """Identify process bottlenecks."""
        bottlenecks = []
        # Check pending approvals older than 2 days
        # Check tasks taking too long
        return bottlenecks
    
    def _generate_suggestions(self):
        """Generate proactive suggestions."""
        suggestions = []
        # Analyze patterns
        # Check subscriptions
        # Identify follow-ups needed
        return suggestions
    
    def _create_briefing(self, start, end, tasks, revenue, bottlenecks, suggestions):
        """Create briefing markdown."""
        # Generate full briefing using template
        pass
    
    def _update_dashboard(self, briefing):
        """Update Dashboard.md with briefing summary."""
        # Extract key metrics
        # Update dashboard
        pass


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='Generate Weekly CEO Briefing')
    parser.add_argument('vault_path', help='Path to vault')
    parser.add_argument('--start', help='Start date (YYYY-MM-DD)')
    parser.add_argument('--end', help='End date (YYYY-MM-DD)')
    parser.add_argument('--daily', action='store_true', help='Generate daily briefing')
    
    args = parser.parse_args()
    
    briefing = WeeklyBriefing(args.vault_path)
    
    if args.daily:
        print("Generating daily briefing...")
    else:
        print("Generating weekly briefing...")
    
    result = briefing.generate(
        start_date=datetime.strptime(args.start, '%Y-%m-%d') if args.start else None,
        end_date=datetime.strptime(args.end, '%Y-%m-%d') if args.end else None
    )
    
    print(f"Briefing generated: {result[:100]}...")
```

---

*Part of AI Employee Gold Tier - Weekly CEO Briefing*
