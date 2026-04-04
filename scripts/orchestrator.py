#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Orchestrator - Process items in Needs_Action folder using Qwen Code.

The orchestrator is the brain of the AI Employee system. It:
1. Scans the Needs_Action folder for pending items
2. Invokes Qwen Code to analyze and create action plans
3. Tracks task completion and moves files to Done
4. Updates the Dashboard with current status

Usage:
    python orchestrator.py /path/to/vault

For one-time processing (Bronze tier):
    python orchestrator.py /path/to/vault --once
"""

import argparse
import subprocess
import sys
import time
import logging
from pathlib import Path
from datetime import datetime
from typing import List, Optional, Dict, Any


class Orchestrator:
    """
    Main orchestrator for the AI Employee system.

    Coordinates between watchers, Qwen Code, and the file system
    to process tasks autonomously.
    """
    
    def __init__(self, vault_path: str, check_interval: int = 60):
        """
        Initialize the orchestrator.
        
        Args:
            vault_path: Path to the Obsidian vault root
            check_interval: Seconds between processing cycles
        """
        self.vault_path = Path(vault_path)
        self.check_interval = check_interval
        
        # Folder references
        self.needs_action = self.vault_path / 'Needs_Action'
        self.done = self.vault_path / 'Done'
        self.plans = self.vault_path / 'Plans'
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.approved = self.vault_path / 'Approved'
        self.logs = self.vault_path / 'Logs'
        self.dashboard = self.vault_path / 'Dashboard.md'
        
        # Ensure directories exist
        for folder in [self.needs_action, self.done, self.plans, 
                       self.pending_approval, self.approved, self.logs]:
            folder.mkdir(parents=True, exist_ok=True)
        
        # Setup logging
        self._setup_logging()
        
        # Track processed files
        self.processed_files: set = set()
    
    def _setup_logging(self):
        """Configure logging."""
        log_file = self.logs / f'orchestrator_{datetime.now().strftime("%Y-%m-%d")}.log'
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger('Orchestrator')
    
    def get_pending_items(self) -> List[Path]:
        """
        Get all pending .md files in Needs_Action folder.
        
        Returns:
            List of Path objects for pending files
        """
        if not self.needs_action.exists():
            return []
        
        pending = []
        for filepath in self.needs_action.iterdir():
            if filepath.suffix == '.md' and filepath not in self.processed_files:
                pending.append(filepath)
        
        return sorted(pending, key=lambda x: x.stat().st_mtime)
    
    def get_approval_items(self) -> List[Path]:
        """
        Get approved items ready for action.
        
        Returns:
            List of Path objects for approved files
        """
        if not self.approved.exists():
            return []
        
        return list(self.approved.glob('*.md'))
    
    def process_with_qwen(self, items: List[Path]) -> bool:
        """
        Process items using Qwen Code.

        This invokes Qwen Code to:
        1. Read the pending items
        2. Analyze what actions are needed
        3. Create a plan in the Plans folder
        4. Execute actions or request approval

        Args:
            items: List of pending item files

        Returns:
            True if processing was successful
        """
        if not items:
            return True

        self.logger.info(f'Processing {len(items)} item(s) with Qwen Code')

        # Build the prompt for Qwen
        prompt = self._build_qwen_prompt(items)

        # Check if qwen is available (use shell=True on Windows for PATH resolution)
        try:
            result = subprocess.run(
                'qwen --version',
                capture_output=True,
                text=True,
                timeout=10,
                shell=True
            )
            qwen_available = result.returncode == 0
            if qwen_available:
                self.logger.info(f'Qwen Code found: {result.stdout.strip()}')
        except (FileNotFoundError, subprocess.TimeoutExpired, Exception) as e:
            qwen_available = False
            self.logger.warning(f'Qwen check failed: {e}')

        if not qwen_available:
            self.logger.warning('Qwen Code not available, creating manual review plan')
            return self._create_manual_plan(items)

        # Invoke Qwen Code with -p flag for non-interactive prompt
        # Use -y flag for YOLO mode (auto-approve actions)
        try:
            # Change to vault directory so Qwen can access files
            # Use shell=True on Windows for proper PATH resolution
            # Set encoding to utf-8 to avoid Windows cp1252 issues
            process = subprocess.Popen(
                f'qwen -y -p "{prompt.replace(chr(10), chr(13) + chr(10))}"',
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding='utf-8',
                errors='replace',
                cwd=str(self.vault_path),
                shell=True
            )

            output, error = process.communicate(timeout=300)  # 5 minute timeout

            # Log output for debugging (encode to avoid console encoding issues)
            if output:
                safe_output = output[:1000].encode('ascii', errors='replace').decode('ascii')
                self.logger.info(f'Qwen output: {safe_output}...')
            if error:
                safe_error = error[:500].encode('ascii', errors='replace').decode('ascii')
                self.logger.warning(f'Qwen stderr: {safe_error}...')

            if process.returncode == 0:
                self.logger.info('Qwen Code processing completed')
                return True
            else:
                self.logger.error(f'Qwen Code error (exit code {process.returncode}): {safe_error}')
                return False

        except subprocess.TimeoutExpired:
            process.kill()
            self.logger.error('Qwen Code timed out')
            return False
        except Exception as e:
            self.logger.error(f'Error invoking Qwen Code: {e}')
            return False

    def _build_qwen_prompt(self, items: List[Path]) -> str:
        """
        Build a prompt for Qwen Code to process items.

        Args:
            items: List of pending items

        Returns:
            Prompt string for Qwen
        """
        item_list = '\n'.join([f'- {item.name}' for item in items])

        prompt = f'''You are an AI Employee assistant. Process the following tasks from the Needs_Action folder.

## Tasks to Process

{item_list}

## Your Instructions

1. Read each file in the Needs_Action folder listed above
2. Analyze what actions are needed based on the content
3. Check the Company_Handbook.md for rules and guidelines
4. Check Business_Goals.md for context on priorities
5. Create a Plan.md file in the Plans folder with:
   - Clear objectives
   - Step-by-step action items with checkboxes
   - Indication of what requires human approval
6. For items that can be completed autonomously:
   - Take the action (if you have tools available)
   - Move the processed file from Needs_Action to Done folder when complete
7. For items requiring approval:
   - Create an approval request file in Pending_Approval folder
   - Wait for human to move it to Approved

## Rules

- Always be professional and thorough
- Follow the Company Handbook rules
- Flag any payment over $200 for approval (move to Pending_Approval)
- Never send communications to new contacts without approval
- Log all actions taken

## Important

After processing each task:
- Move the .md file from Needs_Action/ to Done/ if completed
- Move to Pending_Approval/ if human approval is needed
- Update Dashboard.md with your actions

Begin by reading the files and creating your plan.'''

        return prompt
    
    def _create_manual_plan(self, items: List[Path]) -> bool:
        """
        Create a manual processing plan when Qwen is not available.

        Args:
            items: List of pending items

        Returns:
            True if successful
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        plan_file = self.plans / f'MANUAL_PLAN_{timestamp}.md'

        content = f'''---
created: {self.get_timestamp()}
type: manual_plan
qwen_available: false
status: pending_review
---

# Manual Processing Plan

Qwen Code is not available. Please review the following items manually:

## Items Requiring Attention

'''

        for item in items:
            try:
                item_content = item.read_text()
                content += f'\n### {item.name}\n\n```\n{item_content[:500]}...\n```\n\n'
            except Exception as e:
                content += f'\n### {item.name}\n\n*Error reading file: {e}*\n\n'

        content += '''
## Next Steps

1. Review each item above
2. Take appropriate action
3. Move processed files to /Done folder
4. Update Dashboard.md with completed actions

---

*Created by Orchestrator when Qwen Code was unavailable*
'''

        plan_file.write_text(content)
        self.logger.info(f'Created manual plan: {plan_file.name}')
        return True
    
    def update_dashboard(self):
        """Update the Dashboard.md with current status."""
        if not self.dashboard.exists():
            return

        # Count items in each folder
        pending_count = len(list(self.needs_action.glob('*.md')))
        approval_count = len(list(self.pending_approval.glob('*.md')))
        done_today = len([f for f in self.done.glob('*.md')
                         if datetime.fromtimestamp(f.stat().st_mtime).date() == datetime.now().date()])

        # Get recent activity
        recent_items = []
        all_items = list(self.needs_action.glob('*.md')) + list(self.done.glob('*.md'))
        all_items.sort(key=lambda x: x.stat().st_mtime, reverse=True)

        for item in all_items[:5]:
            status = 'Done' if item.parent == self.done else 'Pending'
            time_str = datetime.fromtimestamp(item.stat().st_mtime).strftime('%H:%M')
            recent_items.append(f'- [{status}] {time_str} - {item.name}')

        # Read current dashboard
        content = self.dashboard.read_text()
        lines = content.split('\n')
        new_lines = []

        # Track if we've updated recent activity section
        activity_updated = False

        for line in lines:
            if '| **Pending Items** |' in line:
                new_lines.append(f'| **Pending Items** | {pending_count} |')
            elif '| **In Progress** |' in line:
                # Calculate in progress count
                in_progress_count = len(list(self.vault_path.glob('In_Progress/*.md')))
                new_lines.append(f'| **In Progress** | {in_progress_count} |')
            elif '| **Awaiting Approval** |' in line:
                new_lines.append(f'| **Awaiting Approval** | {approval_count} |')
            elif '| **Completed Today** |' in line:
                new_lines.append(f'| **Completed Today** | {done_today} |')
            elif line.strip() == '*No pending messages*':
                new_lines.append(line)
            elif line.strip() == '*No active projects*':
                new_lines.append(line)
            elif '## Recent Activity' in line:
                # Add recent activity items after the header
                new_lines.append(line)
                if recent_items and not activity_updated:
                    new_lines.extend(recent_items)
                    activity_updated = True
            elif line.startswith('- [Pending]') or line.startswith('- [Done]'):
                # Skip old activity lines (they'll be replaced above)
                continue
            else:
                new_lines.append(line)

        # Update last_updated timestamp in frontmatter
        new_content = '\n'.join(new_lines)
        import re
        # Match any last_updated line with any timestamp format
        new_content = re.sub(
            r'last_updated:.*',
            f'last_updated: {self.get_timestamp()}',
            new_content
        )

        self.dashboard.write_text(new_content)
        self.logger.info('Dashboard updated')
    
    def get_timestamp(self) -> str:
        """Get current timestamp in ISO format."""
        return datetime.now().isoformat()
    
    def run_cycle(self):
        """Run one processing cycle."""
        self.logger.info('Starting processing cycle')

        # Get pending items
        pending = self.get_pending_items()

        if pending:
            # Process with Qwen
            success = self.process_with_qwen(pending)

            if success:
                for item in pending:
                    self.processed_files.add(item)

        # Check for approved items
        approved = self.get_approval_items()
        if approved:
            self.logger.info(f'Found {len(approved)} approved item(s) for action')
            # In Bronze tier, we just log these for manual processing
            # Higher tiers would invoke MCP servers here

        # Update dashboard
        self.update_dashboard()

        self.logger.info('Processing cycle complete')
    
    def run(self, once: bool = False):
        """
        Main run loop.
        
        Args:
            once: If True, run one cycle and exit
        """
        self.logger.info(f'Starting Orchestrator')
        self.logger.info(f'Vault path: {self.vault_path}')
        
        try:
            if once:
                self.run_cycle()
            else:
                while True:
                    self.run_cycle()
                    time.sleep(self.check_interval)
        except KeyboardInterrupt:
            self.logger.info('Orchestrator stopped by user')
        except Exception as e:
            self.logger.error(f'Fatal error: {e}', exc_info=True)
            raise


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='AI Employee Orchestrator - Process tasks with Qwen Code'
    )
    parser.add_argument(
        'vault_path',
        type=str,
        help='Path to the Obsidian vault root'
    )
    parser.add_argument(
        '--interval', '-i',
        type=int,
        default=60,
        help='Check interval in seconds (default: 60)'
    )
    parser.add_argument(
        '--once',
        action='store_true',
        help='Run one cycle and exit (for manual triggering)'
    )
    
    args = parser.parse_args()
    
    orchestrator = Orchestrator(args.vault_path, args.interval)
    orchestrator.run(once=args.once)


if __name__ == '__main__':
    main()
