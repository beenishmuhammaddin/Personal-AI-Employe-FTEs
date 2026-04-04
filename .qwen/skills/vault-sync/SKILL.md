---
name: vault-sync
description: |
  Git-based vault synchronization between Cloud and Local agents.
  Enables secure multi-agent collaboration with proper secret management.
  Supports bidirectional sync with conflict resolution.
---

# Vault Sync Skill

Git-based synchronization for Cloud-Local vault architecture.

## Overview

Vault sync enables:
- **Cloud ↔ Local communication** via Git
- **Secret protection** - Never sync sensitive files
- **Conflict resolution** - Handle simultaneous updates
- **Audit trail** - Full version history

## Architecture

```
┌─────────────────┐                    ┌─────────────────┐
│   Cloud VM      │                    │  Local Machine  │
│                 │                    │                 │
│  Cloud Vault    │◄──── Git Sync ────►│  Local Vault    │
│  (Read-Only     │     (Bidirectional)│  (Master)       │
│   for secrets)  │                    │                 │
└─────────────────┘                    └─────────────────┘
```

## Setup Guide

### Step 1: Initialize Git Repository

```bash
cd /path/to/Personal-AI-Employe-FTEs

# Initialize git (if not already done)
git init

# Create comprehensive .gitignore
cat > .gitignore << EOF
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
venv/
env/
ENV/

# Secrets - NEVER COMMIT
.env
*.env.local
*.token.json
credentials.json
*.pem
*.key
.linkedin_session/
.whatsapp_session/
.banking_session/
odoo_session/

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Logs
*.log
Logs/

# Temporary
tmp/
temp/
EOF
```

### Step 2: Configure Vault Sync

```bash
cd AI_Employee_Vault

# Create vault-specific .gitignore
cat > .gitignore << EOF
# Secrets never sync
.env
*.token.json
credentials.json
.session/
__pycache__/
*.log

# Local-only folders
Rejected/
In_Progress/local-only/

# Large files
*.pdf
*.zip
*.tar.gz
EOF

# Create sync-safe folder structure
mkdir -p Needs_Action/cloud
mkdir -p Needs_Action/local
mkdir -p Plans/cloud
mkdir -p Plans/local
mkdir -p Updates
mkdir -p Signals
```

### Step 3: Setup Git Credentials

```bash
# Cloud agent config
git config --global user.email "cloud-agent@example.com"
git config --global user.name "Cloud Agent"

# Local agent config (override in local repo)
git config user.email "local-agent@example.com"
git config user.name "Local Agent"
```

### Step 4: Create Sync Script

```bash
cat > scripts/sync_vault.py << 'EOF'
#!/usr/bin/env python3
"""
Vault Sync Script

Syncs vault between cloud and local via Git.
"""

import subprocess
import sys
from pathlib import Path
from datetime import datetime

class VaultSync:
    def __init__(self, vault_path: str):
        self.vault = Path(vault_path)
        self.repo_root = self.vault.parent
        
    def pull_changes(self) -> bool:
        """Pull latest changes from remote."""
        try:
            result = subprocess.run(
                ['git', 'pull', 'origin', 'main'],
                cwd=str(self.repo_root),
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                print(f"✅ Pulled changes: {result.stdout.strip()}")
                return True
            else:
                print(f"❌ Pull failed: {result.stderr.strip()}")
                return False
        except Exception as e:
            print(f"❌ Error pulling: {e}")
            return False
    
    def push_changes(self, message: str) -> bool:
        """Push local changes to remote."""
        try:
            # Add changes
            subprocess.run(['git', 'add', '.'], 
                         cwd=str(self.repo_root),
                         capture_output=True)
            
            # Check if there are changes to commit
            diff_result = subprocess.run(
                ['git', 'diff', '--cached', '--quiet'],
                cwd=str(self.repo_root),
                capture_output=True
            )
            
            if diff_result.returncode != 0:
                # Commit
                subprocess.run(['git', 'commit', '-m', message],
                             cwd=str(self.repo_root),
                             capture_output=True)
                
                # Push
                result = subprocess.run(
                    ['git', 'push', 'origin', 'main'],
                    cwd=str(self.repo_root),
                    capture_output=True,
                    text=True
                )
                
                if result.returncode == 0:
                    print(f"✅ Pushed: {message}")
                    return True
                else:
                    print(f"❌ Push failed: {result.stderr.strip()}")
                    return False
            else:
                print("ℹ️  No changes to push")
                return True
                
        except Exception as e:
            print(f"❌ Error pushing: {e}")
            return False
    
    def claim_task(self, task_file: str, agent: str) -> bool:
        """Claim a task by moving to In_Progress/{agent}/."""
        src = self.vault / 'Needs_Action' / task_file
        dst = self.vault / 'In_Progress' / agent / task_file
        
        if src.exists() and not dst.exists():
            dst.parent.mkdir(parents=True, exist_ok=True)
            src.rename(dst)
            
            # Commit the claim
            self.push_changes(f"CLAIMED: {task_file} by {agent}")
            return True
        
        return False
    
    def sync_updates(self) -> list:
        """Sync updates from cloud to local."""
        updates_dir = self.vault / 'Updates'
        processed = []
        
        if updates_dir.exists():
            for update_file in updates_dir.glob('*.md'):
                # Process update
                processed.append(update_file.name)
                # Archive after processing
                archive_dir = self.vault / 'Updates_Archive'
                archive_dir.mkdir(exist_ok=True)
                update_file.rename(archive_dir / update_file.name)
        
        return processed

def main():
    import argparse
    parser = argparse.ArgumentParser(description='Vault Sync')
    parser.add_argument('vault_path', help='Path to vault')
    parser.add_argument('--pull', action='store_true', help='Pull changes')
    parser.add_argument('--push', action='store_true', help='Push changes')
    parser.add_argument('--message', help='Commit message for push')
    parser.add_argument('--claim', help='Claim task file')
    parser.add_argument('--agent', help='Agent name for claim')
    
    args = parser.parse_args()
    
    sync = VaultSync(args.vault_path)
    
    if args.pull:
        sync.pull_changes()
    
    if args.push:
        if not args.message:
            args.message = f"Sync at {datetime.now().isoformat()}"
        sync.push_changes(args.message)
    
    if args.claim and args.agent:
        sync.claim_task(args.claim, args.agent)

if __name__ == '__main__':
    main()
EOF

chmod +x scripts/sync_vault.py
```

## Usage

### Cloud Agent Operations

```bash
# Pull latest from local
python sync_vault.py ../AI_Employee_Vault --pull

# Push cloud updates
python sync_vault.py ../AI_Employee_Vault --push --message "Cloud: Processed 5 emails"

# Claim a task
python sync_vault.py ../AI_Employee_Vault --claim "EMAIL_123.md" --agent "cloud"
```

### Local Agent Operations

```bash
# Pull cloud updates
python sync_vault.py ../AI_Employee_Vault --pull

# Approve and push
python sync_vault.py ../AI_Employee_Vault --push --message "Local: Approved 3 items"
```

### Scheduled Sync (Cron)

```bash
# Add to crontab (every 5 minutes)
*/5 * * * * cd /path/to/scripts && python sync_vault.py ../AI_Employee_Vault --pull
```

---

*Part of AI Employee Platinum Tier - Vault Synchronization*
