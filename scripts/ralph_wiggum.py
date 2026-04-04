#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ralph Wiggum Persistence Loop

Keeps Qwen Code working until tasks are complete.
Intercepts exit attempts and re-injects prompts until work is done.

Usage:
    python ralph_wiggum.py /path/to/vault "Your prompt here"
    python ralph_wiggum.py /path/to/vault "Prompt" --max-iterations 10
    python ralph_wiggum.py /path/to/vault "Prompt" --completion-promise "TASK_COMPLETE"
"""

import argparse
import subprocess
import sys
import time
import json
from pathlib import Path
from datetime import datetime


class RalphWiggumLoop:
    """Keeps Qwen Code working until task is complete."""
    
    def __init__(
        self,
        vault_path: str,
        prompt: str,
        max_iterations: int = 10,
        completion_check_file: str = None,
        completion_promise: str = None
    ):
        self.vault_path = Path(vault_path)
        self.prompt = prompt
        self.max_iterations = max_iterations
        self.completion_check_file = completion_check_file
        self.completion_promise = completion_promise
        
        # Folders
        self.needs_action = self.vault_path / 'Needs_Action'
        self.done = self.vault_path / 'Done'
        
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
            if done_path.exists():
                return True
        
        # Method 2: Check if Needs_Action is empty
        pending = list(self.needs_action.glob('*.md'))
        return len(pending) == 0
    
    def _check_completion_promise(self, output: str):
        """Check if output contains completion promise."""
        if not self.completion_promise:
            return False
        return f'<promise>{self.completion_promise}</promise>' in output
    
    def run(self):
        """Run the Ralph Wiggum loop."""
        print(f"\n{'='*60}")
        print(f"🔄 Ralph Wiggum Persistence Loop")
        print(f"{'='*60}")
        print(f"Vault: {self.vault_path}")
        print(f"Max iterations: {self.max_iterations}")
        print(f"Prompt: {self.prompt[:100]}...")
        print(f"{'='*60}\n")
        
        state = self._load_state()
        self.iteration = state.get('iteration', 0)
        
        while self.iteration < self.max_iterations:
            self.iteration += 1
            print(f"\n{'='*60}")
            print(f"📋 Iteration {self.iteration}/{self.max_iterations}")
            print(f"{'='*60}")
            
            # Run Qwen Code
            print("⏳ Running Qwen Code...")
            try:
                result = subprocess.run(
                    'C:\\Users\\Hp\\AppData\\Roaming\\npm\\qwen.cmd -p ' + self.prompt,
                    cwd=str(self.vault_path),
                    capture_output=True,
                    text=True,
                    timeout=300  # 5 minute timeout
                )
                
                output = result.stdout + result.stderr
                
                print(f"✅ Qwen Code executed")
                
                # Check completion
                if self._is_task_complete():
                    print("\n✅ Task complete! File moved to /Done")
                    state['completed'] = True
                    self._save_state(state)
                    self._cleanup()
                    return True
                
                # Check for completion promise
                if self._check_completion_promise(output):
                    print("\n✅ Completion promise detected!")
                    state['completed'] = True
                    self._save_state(state)
                    self._cleanup()
                    return True
                
                # Task not complete - continue loop
                print("\n⚠️  Task not complete, continuing...")
                print(f"   Output preview: {output[:300]}...")
                
                # Save state
                state['iteration'] = self.iteration
                state['last_output'] = output[:1000]
                state['last_run'] = datetime.now().isoformat()
                self._save_state(state)
                
                # Small delay before retry
                time.sleep(2)
                
            except subprocess.TimeoutExpired:
                print("⚠️  Qwen Code timed out (5 min)")
                state['iteration'] = self.iteration
                state['error'] = 'timeout'
                self._save_state(state)
                time.sleep(5)
            except Exception as e:
                print(f"❌ Error: {e}")
                state['iteration'] = self.iteration
                state['error'] = str(e)
                self._save_state(state)
                break
        
        # Max iterations reached
        print(f"\n{'='*60}")
        print(f"❌ Max iterations ({self.max_iterations}) reached")
        print(f"   Task may be stuck - manual intervention required")
        print(f"{'='*60}")
        self._cleanup()
        return False
    
    def _cleanup(self):
        """Clean up state file."""
        if self.state_file.exists():
            self.state_file.unlink()
            print("🧹 State file cleaned up")


def main():
    """Main entry point."""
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
    
    print(f"\n{'='*60}")
    if success:
        print("✅ Ralph Wiggum loop completed successfully!")
    else:
        print("⚠️  Ralph Wiggum loop did not complete task")
    print(f"{'='*60}\n")
    
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
