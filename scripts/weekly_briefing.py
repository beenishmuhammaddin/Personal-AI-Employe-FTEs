#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Weekly CEO Briefing Generator

Analyzes business metrics and generates executive briefing every week.

Usage:
    python weekly_briefing.py /path/to/vault
    python weekly_briefing.py /path/to/vault --start 2026-03-01 --end 2026-03-07
    python weekly_briefing.py /path/to/vault --daily
"""

import argparse
import json
import re
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Any


class WeeklyBriefing:
    """Generate weekly CEO briefing."""
    
    def __init__(self, vault_path: str):
        self.vault = Path(vault_path)
        self.briefings = self.vault / 'Briefings'
        self.done = self.vault / 'Done'
        self.invoices = self.vault / 'Invoices'
        self.accounting = self.vault / 'Accounting'
        self.dashboard = self.vault / 'Dashboard.md'
        self.business_goals = self.vault / 'Business_Goals.md'
        
        self.briefings.mkdir(parents=True, exist_ok=True)
    
    def generate(self, start_date: datetime = None, end_date: datetime = None) -> str:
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
        upcoming = self._get_upcoming_deadlines()
        
        # Calculate metrics
        health_score = self._calculate_health_score(revenue, completed_tasks, bottlenecks)
        
        # Generate briefing
        briefing = self._create_briefing(
            start_date, end_date,
            completed_tasks, revenue,
            bottlenecks, suggestions,
            upcoming, health_score
        )
        
        # Save
        filename = f'{end_date.strftime("%Y-%m-%d")}_Weekly_Briefing.md'
        filepath = self.briefings / filename
        filepath.write_text(briefing, encoding='utf-8')
        
        # Update dashboard
        self._update_dashboard(briefing)
        
        print(f"✅ Weekly briefing generated: {filename}")
        return briefing
    
    def _get_completed_tasks(self, start: datetime, end: datetime) -> List[Dict]:
        """Get tasks completed in date range."""
        tasks = []
        for f in self.done.glob('*.md'):
            mtime = datetime.fromtimestamp(f.stat().st_mtime)
            if start <= mtime <= end:
                content = f.read_text()
                task_type = self._get_task_type(content)
                tasks.append({
                    'file': f.name,
                    'completed': mtime,
                    'type': task_type
                })
        return tasks
    
    def _get_task_type(self, content: str) -> str:
        """Determine task type from content."""
        if 'type: email' in content.lower():
            return 'Email'
        elif 'type: whatsapp' in content.lower():
            return 'WhatsApp'
        elif 'type: linkedin' in content.lower():
            return 'LinkedIn'
        elif 'type: file_drop' in content.lower():
            return 'File'
        else:
            return 'Other'
    
    def _calculate_revenue(self, start: datetime, end: datetime) -> Dict:
        """Calculate revenue from invoices."""
        total = 0.0
        invoices = []
        
        for f in self.invoices.glob('*.md'):
            content = f.read_text()
            
            # Parse amount from frontmatter
            amount_match = re.search(r'amount:\s*([\d.]+)', content)
            if amount_match:
                amount = float(amount_match.group(1))
                
                # Parse date
                date_match = re.search(r'issued:\s*(\d{4}-\d{2}-\d{2})', content)
                if date_match:
                    try:
                        invoice_date = datetime.strptime(date_match.group(1), '%Y-%m-%d')
                        if start <= invoice_date <= end:
                            total += amount
                            invoices.append({
                                'file': f.name,
                                'amount': amount,
                                'date': invoice_date
                            })
                    except:
                        pass
        
        return {'total': total, 'invoices': invoices}
    
    def _identify_bottlenecks(self) -> List[Dict]:
        """Identify process bottlenecks."""
        bottlenecks = []
        
        # Check pending approvals older than 2 days
        pending_approval = self.vault / 'Pending_Approval'
        if pending_approval.exists():
            for f in pending_approval.glob('*.md'):
                mtime = datetime.fromtimestamp(f.stat().st_mtime)
                age = datetime.now() - mtime
                if age.days > 2:
                    bottlenecks.append({
                        'type': 'approval_delay',
                        'file': f.name,
                        'age_days': age.days,
                        'impact': 'Task waiting for approval'
                    })
        
        # Check Needs_Action older than 3 days
        needs_action = self.vault / 'Needs_Action'
        if needs_action.exists():
            for f in needs_action.glob('*.md'):
                mtime = datetime.fromtimestamp(f.stat().st_mtime)
                age = datetime.now() - mtime
                if age.days > 3:
                    bottlenecks.append({
                        'type': 'processing_delay',
                        'file': f.name,
                        'age_days': age.days,
                        'impact': 'Task not processed'
                    })
        
        return bottlenecks
    
    def _generate_suggestions(self) -> List[Dict]:
        """Generate proactive suggestions."""
        suggestions = []
        
        # Check for overdue invoices (would need due date parsing)
        # Check for subscription patterns in accounting
        # Check for follow-ups needed
        
        # Example: Check for old files in Pending_Approval
        pending = self.vault / 'Pending_Approval'
        if pending.exists():
            old_approvals = [f for f in pending.glob('*.md')
                           if datetime.fromtimestamp(f.stat().st_mtime) < datetime.now() - timedelta(days=2)]
            if old_approvals:
                suggestions.append({
                    'category': 'Process',
                    'title': 'Review pending approvals',
                    'description': f'{len(old_approvals)} approvals waiting > 2 days',
                    'action': 'Review and approve/reject pending items'
                })
        
        return suggestions
    
    def _get_upcoming_deadlines(self) -> List[Dict]:
        """Get upcoming deadlines from business goals."""
        deadlines = []
        
        if self.business_goals.exists():
            content = self.business_goals.read_text()
            # Parse for dates (simplified)
            # In production, would use proper YAML parsing
            date_pattern = r'(\d{4}-\d{2}-\d{2})'
            dates = re.findall(date_pattern, content)
            for date_str in dates[:5]:  # Limit to 5
                try:
                    date = datetime.strptime(date_str, '%Y-%m-%d')
                    if date > datetime.now():
                        days_until = (date - datetime.now()).days
                        deadlines.append({
                            'date': date,
                            'days_remaining': days_until,
                            'description': f'Deadline: {date_str}'
                        })
                except:
                    pass
        
        return sorted(deadlines, key=lambda x: x['days_remaining'])[:5]
    
    def _calculate_health_score(self, revenue: Dict, tasks: List, bottlenecks: List) -> float:
        """Calculate business health score (0-10)."""
        score = 5.0  # Base score
        
        # Revenue bonus
        if revenue['total'] > 0:
            score += min(3.0, revenue['total'] / 1000)
        
        # Task completion bonus
        if len(tasks) > 10:
            score += 1.0
        elif len(tasks) > 30:
            score += 2.0
        
        # Bottleneck penalty
        score -= len(bottlenecks) * 0.5
        
        return max(0, min(10, score))
    
    def _create_briefing(self, start: datetime, end: datetime,
                        tasks: List, revenue: Dict,
                        bottlenecks: List, suggestions: List,
                        upcoming: List, health_score: float) -> str:
        """Create briefing markdown."""
        
        # Determine health emoji
        if health_score >= 8:
            health_emoji = '🟢'
        elif health_score >= 5:
            health_emoji = '🟡'
        else:
            health_emoji = '🔴'
        
        # Task type counts
        task_counts = {}
        for t in tasks:
            task_counts[t['type']] = task_counts.get(t['type'], 0) + 1
        
        content = f'''---
generated: {datetime.now().isoformat()}
period: {start.strftime("%Y-%m-%d")} to {end.strftime("%Y-%m-%d")}
type: weekly_briefing
health_score: {health_score:.1f}
---

# Monday Morning CEO Briefing

## Week of {start.strftime("%b %d")} - {end.strftime("%b %d, %Y")}

---

## Executive Summary

**Business Health Score:** {health_emoji} {health_score:.1f}/10

**Highlights:**
- Revenue this week: ${revenue['total']:,.2f}
- Tasks completed: {len(tasks)}
- Bottlenecks identified: {len(bottlenecks)}

---

## Revenue

### This Week

| Metric | Amount |
|--------|--------|
| **Total Revenue** | ${revenue['total']:,.2f} |
| Invoices Count | {len(revenue['invoices'])} |
| Average Invoice | ${revenue['total']/len(revenue['invoices']) if revenue['invoices'] else 0:,.2f} |

### Invoice Details

'''
        
        if revenue['invoices']:
            content += '| File | Amount | Date |\n|------|--------|------|\n'
            for inv in revenue['invoices']:
                content += f"| {inv['file']} | ${inv['amount']:,.2f} | {inv['date'].strftime('%Y-%m-%d')} |\n"
        else:
            content += '*No invoices this week*\n'
        
        content += f'''
---

## Completed Tasks

**Total:** {len(tasks)} tasks

| Category | Count |
|----------|-------|
'''
        
        for task_type, count in sorted(task_counts.items()):
            content += f'| {task_type} | {count} |\n'
        
        content += f'''
---

## Bottlenecks

'''
        
        if bottlenecks:
            content += '| Issue | File | Age | Impact |\n|-------|------|-----|--------|\n'
            for b in bottlenecks:
                content += f"| {b['type']} | {b['file']} | {b['age_days']} days | {b['impact']} |\n"
        else:
            content += '*No bottlenecks identified* ✅\n'
        
        content += f'''
---

## Proactive Suggestions

'''
        
        if suggestions:
            for i, s in enumerate(suggestions, 1):
                content += f'''### {i}. {s['title']}
**Category:** {s['category']}

{s['description']}

**Action:** {s['action']}

'''
        else:
            content += '*No suggestions at this time*\n'
        
        content += f'''
---

## Upcoming Deadlines

'''
        
        if upcoming:
            content += '| Deadline | Days Remaining |\n|----------|----------------|\n'
            for d in upcoming:
                content += f"| {d['date'].strftime('%Y-%m-%d')} | {d['days_remaining']} days |\n"
        else:
            content += '*No upcoming deadlines*\n'
        
        content += f'''
---

## Key Metrics

| Metric | Value |
|--------|-------|
| Tasks Completed | {len(tasks)} |
| Revenue | ${revenue['total']:,.2f} |
| Bottlenecks | {len(bottlenecks)} |
| Suggestions | {len(suggestions)} |

---

*Generated by AI Employee v0.3 (Gold Tier)*
*Next briefing: {(end + timedelta(days=7)).strftime("%Y-%m-%d")}*
'''
        
        return content
    
    def _update_dashboard(self, briefing: str):
        """Update Dashboard.md with briefing summary."""
        if not self.dashboard.exists():
            return
        
        content = self.dashboard.read_text()
        
        # Extract key metrics from briefing
        revenue_match = re.search(r'\*\*Total Revenue\*\* \| \$([0-9,\.]+)', briefing)
        tasks_match = re.search(r'\*\*Total:\*\* (\d+) tasks', briefing)
        
        # Update dashboard sections (simplified)
        if revenue_match:
            revenue = revenue_match.group(1)
            content = re.sub(
                r'(\*\*Current Balance:\*\* \$)[0-9,\.]+',
                f'\\g<1>{revenue}',
                content
            )
        
        # Add last updated
        content = re.sub(
            r'last_updated:.*',
            f'last_updated: {datetime.now().isoformat()}',
            content
        )
        
        self.dashboard.write_text(content)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description='Generate Weekly CEO Briefing')
    parser.add_argument('vault_path', help='Path to Obsidian vault')
    parser.add_argument('--start', help='Start date (YYYY-MM-DD)')
    parser.add_argument('--end', help='End date (YYYY-MM-DD)')
    parser.add_argument('--daily', action='store_true', help='Generate daily briefing')
    
    args = parser.parse_args()
    
    briefing = WeeklyBriefing(args.vault_path)
    
    if args.daily:
        print("Generating daily briefing...")
        end = datetime.now()
        start = end - timedelta(days=1)
    else:
        print("Generating weekly briefing...")
        end = datetime.now()
        start = end - timedelta(days=7)
    
    if args.start:
        start = datetime.strptime(args.start, '%Y-%m-%d')
    if args.end:
        end = datetime.strptime(args.end, '%Y-%m-%d')
    
    briefing.generate(start, end)


if __name__ == '__main__':
    main()
