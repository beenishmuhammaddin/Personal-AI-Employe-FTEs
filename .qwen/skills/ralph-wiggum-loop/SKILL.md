---
name: ralph-wiggum-loop
description: |
  Ralph Wiggum persistence loop for AI Employee - keeps Qwen Code working
  autonomously until tasks are complete. Prevents "lazy agent" problem by
  intercepting exit attempts and re-injecting prompts until work is done.
  
  Named after the Simpsons character who never gives up.
---

# Ralph Wiggum Persistence Loop

Keep Qwen Code working autonomously until tasks are complete.

## Overview

The Ralph Wiggum pattern solves the "lazy agent" problem where AI exits before completing multi-step tasks.

### How It Works

```
1. Orchestrator creates state file with prompt
   ↓
2. Qwen Code works on task
   ↓
3. Qwen Code tries to exit
   ↓
4. Stop hook checks: Is task file in /Done?
   ↓
5. YES → Allow exit (complete)
6. NO  → Block exit, re-inject prompt (loop continues)
   ↓
7. Repeat until complete or max iterations
```

## Two Completion Strategies

### 1. Promise-Based (Simple)

Qwen Code outputs a special completion marker:

```
<promise>TASK_COMPLETE</promise>
```

**Usage:**
```bash
# Start Ralph loop with promise detection
/ralph-loop "Process all files in /Needs_Action, move to /Done when complete" \
  --completion-promise "TASK_COMPLETE" \
  --max-iterations 10
```

### 2. File Movement (Advanced - Recommended)

Stop hook detects when task file moves to `/Done`.

**More reliable** because:
- Completion is natural part of workflow
- No special output format needed
- Orchestrator creates state file programmatically

## Implementation

### Python Stop Hook

```python
#!/usr/bin/env python3
"""
Ralph Wiggum Stop Hook

Intercepts Qwen Code exit and checks if task is complete.
If not, re-injects the prompt to continue working.
"""

import subprocess
import sys
import time
import json
from pathlib import Path
from datetime import datetime


class RalphWiggumLoop:
    """
    Keeps Qwen Code working until task is complete.
    """
    
    def __init__(
        self,
        vault_path: str,
        prompt: str,
        max_iterations: int = 10,
        completion_check_file: str = None
    ):
        self.vault_path = Path(vault_path)
        self.prompt = prompt
        self.max_iterations = max_iterations
        self.completion_check_file = completion_check_file
        
        # Folders
        self.needs_action = self.vault_path / 'Needs_Action'
        self.done = self.vault_path / 'Done'
        self.plans = self.vault_path / 'Plans'
        
        # State
        self.iteration = 0
        self.state_file = self.vault_path / '.ralph_state.json'
    
    def _load_state(self):
        """Load state from disk."""
        if self.state_file.exists():
            return json.loads(self.state_file.read_text())
        return {'iteration': 0, 'completed': False}
    
    def _save_state(self, state):
        """Save state to disk."""
        self.state_file.write_text(json.dumps(state, indent=2))
    
    def _is_task_complete(self):
        """Check if task is complete."""
        # Method 1: Check if completion_check_file moved to Done
        if self.completion_check_file:
            done_path = self.done / self.completion_check_file
            return done_path.exists()
        
        # Method 2: Check if Needs_Action is empty
        pending = list(self.needs_action.glob('*.md'))
        return len(pending) == 0
    
    def _check_completion_promise(self, output: str, promise: str):
        """Check if output contains completion promise."""
        return f'<promise>{promise}</promise>' in output
    
    def run(self):
        """Run the Ralph Wiggum loop."""
        print(f"🔄 Starting Ralph Wiggum Loop")
        print(f"   Vault: {self.vault_path}")
        print(f"   Max iterations: {self.max_iterations}")
        print(f"   Prompt: {self.prompt[:100]}...")
        
        state = self._load_state()
        self.iteration = state.get('iteration', 0)
        
        while self.iteration < self.max_iterations:
            self.iteration += 1
            print(f"\n{'='*60}")
            print(f"📋 Iteration {self.iteration}/{self.max_iterations}")
            print(f"{'='*60}")
            
            # Run Qwen Code
            result = subprocess.run(
                ['qwen', '-p', self.prompt],
                cwd=str(self.vault_path),
                capture_output=True,
                text=True
            )
            
            output = result.stdout + result.stderr
            
            # Check completion
            if self._is_task_complete():
                print("\n✅ Task complete! File moved to /Done")
                state['completed'] = True
                self._save_state(state)
                self._cleanup()
                return True
            
            # Check for completion promise
            if self.completion_promise and self._check_completion_promise(output, self.completion_promise):
                print("\n✅ Completion promise detected!")
                state['completed'] = True
                self._save_state(state)
                self._cleanup()
                return True
            
            # Task not complete - continue loop
            print("\n⚠️  Task not complete, continuing...")
            print(f"   Output: {output[:200]}...")
            
            # Save state
            state['iteration'] = self.iteration
            state['last_output'] = output[:1000]
            self._save_state(state)
            
            # Small delay before retry
            time.sleep(2)
        
        # Max iterations reached
        print(f"\n❌ Max iterations ({self.max_iterations}) reached")
        print("   Task may be stuck - manual intervention required")
        self._cleanup()
        return False
    
    def _cleanup(self):
        """Clean up state file."""
        if self.state_file.exists():
            self.state_file.unlink()


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Ralph Wiggum Persistence Loop')
    parser.add_argument('vault_path', help='Path to Obsidian vault')
    parser.add_argument('prompt', help='Prompt to give Qwen Code')
    parser.add_argument('--max-iterations', type=int, default=10, help='Max iterations')
    parser.add_argument('--completion-promise', help='Completion promise marker')
    parser.add_argument('--check-file', help='File to check for completion')
    
    args = parser.parse_args()
    
    loop = RalphWiggumLoop(
        vault_path=args.vault_path,
        prompt=args.prompt,
        max_iterations=args.max_iterations,
        completion_check_file=args.check_file,
        completion_promise=args.completion_promise
    )
    
    success = loop.run()
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
```

## Integration with Orchestrator

### Modified Orchestrator with Ralph Loop

```python
# In orchestrator.py

def process_with_qwen_ralph(self, items: List[Path]) -> bool:
    """Process items using Qwen Code with Ralph Wiggum loop."""
    
    prompt = self._build_qwen_prompt(items)
    
    # Start Ralph loop
    loop = RalphWiggumLoop(
        vault_path=str(self.vault_path),
        prompt=prompt,
        max_iterations=5,
        completion_check_file=items[0].name if items else None
    )
    
    success = loop.run()
    
    if success:
        self.logger.info('Ralph Wiggum loop completed successfully')
        return True
    else:
        self.logger.error('Ralph Wiggum loop failed to complete task')
        return False
```

## Usage Examples

### Example 1: Process All Pending Tasks

```bash
cd scripts

# Run with file completion check
python ralph_wiggum.py ..\AI_Employee_Vault \
  "Process all files in Needs_Action folder. For each file:
   1. Read and understand the task
   2. Take necessary action
   3. Move file to Done folder when complete
   Output <promise>TASK_COMPLETE</promise> when all tasks are done." \
  --max-iterations 10 \
  --completion-promise "TASK_COMPLETE"
```

### Example 2: Complex Multi-Step Task

```bash
python ralph_wiggum.py ..\AI_Employee_Vault \
  "Complete the invoice workflow:
   1. Read client invoice request from Needs_Action
   2. Create invoice in Invoices folder
   3. Create email draft in Pending_Approval
   4. Move original request to Done" \
  --max-iterations 5 \
  --check-file "EMAIL_request.md"
```

### Example 3: Weekly Briefing Generation

```bash
python ralph_wiggum.py ..\AI_Employee_Vault \
  "Generate weekly CEO briefing:
   1. Analyze all completed tasks in Done folder
   2. Calculate revenue from Invoices
   3. Identify bottlenecks
   4. Generate suggestions
   5. Create Briefings/YYYY-MM-DD_Weekly_Briefing.md" \
  --max-iterations 3
```

## Configuration

### State File Format

```json
{
  "iteration": 3,
  "completed": false,
  "last_output": "Qwen Code output from last iteration...",
  "timestamp": "2026-03-04T10:30:00Z"
}
```

### Best Practices

1. **Set reasonable max_iterations** (5-10 typically)
2. **Use file movement detection** when possible (more reliable)
3. **Log each iteration** for debugging
4. **Clean up state file** after completion
5. **Alert human** if max iterations reached

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Loop never completes | Check task requirements, may be impossible |
| Exits too early | Use file movement detection instead of promise |
| Max iterations reached | Task may need human intervention |
| State file not cleaned | Manual delete `.ralph_state.json` |

---

*Part of AI Employee Gold Tier - Ralph Wiggum Persistence Loop*
*Reference: https://github.com/anthropics/claude-code/tree/main/.claude/plugins/ralph-wiggum*
