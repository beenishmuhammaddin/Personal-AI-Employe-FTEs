#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI Employee - Master Runner

Starts all watchers and the orchestrator together.
Perfect for running the complete AI Employee system.

Usage:
    python run_all.py /path/to/vault
    python run_all.py /path/to/vault --gmail --linkedin --filesystem
"""

import argparse
import subprocess
import sys
import time
import signal
import threading
from pathlib import Path
from datetime import datetime


class AIEmployeeRunner:
    """Manages all AI Employee processes."""
    
    def __init__(self, vault_path: str):
        self.vault_path = Path(vault_path)
        self.scripts_dir = Path(__file__).parent
        self.processes = []
        self.running = True
        
        # Setup signal handlers
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
    
    def _signal_handler(self, signum, frame):
        """Handle shutdown signals."""
        print("\n\n🛑 Shutting down AI Employee...")
        self.running = False
        self._cleanup()
        sys.exit(0)
    
    def _cleanup(self):
        """Clean up all processes."""
        print("Stopping all processes...")
        for proc in self.processes:
            if proc.poll() is None:
                proc.terminate()
                print(f"  ✅ Stopped {proc.args}")
    
    def start_watcher(self, name: str, script: str, args: list):
        """Start a watcher process."""
        cmd = [sys.executable, str(self.scripts_dir / script)] + args
        
        print(f"📡 Starting {name}...")
        proc = subprocess.Popen(
            cmd,
            cwd=str(self.scripts_dir),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1
        )
        self.processes.append(proc)
        
        # Start output thread
        def read_output():
            for line in proc.stdout:
                if self.running:
                    print(f"[{name}] {line.strip()}")
        
        thread = threading.Thread(target=read_output, daemon=True)
        thread.start()
        
        return proc
    
    def start_orchestrator(self, interval: int = 60):
        """Start the orchestrator process."""
        cmd = [
            sys.executable,
            str(self.scripts_dir / 'orchestrator.py'),
            str(self.vault_path),
            '--interval', str(interval)
        ]
        
        print(f"🧠 Starting Orchestrator (interval: {interval}s)...")
        proc = subprocess.Popen(
            cmd,
            cwd=str(self.scripts_dir),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1
        )
        self.processes.append(proc)
        
        # Start output thread
        def read_output():
            for line in proc.stdout:
                if self.running:
                    print(f"[Orchestrator] {line.strip()}")
        
        thread = threading.Thread(target=read_output, daemon=True)
        thread.start()
        
        return proc
    
    def run(self, enable_gmail=True, enable_linkedin=False, enable_filesystem=True, 
            orchestrator_interval=60):
        """Run all enabled components."""
        
        print("\n" + "="*60)
        print("🤖 AI Employee - Silver Tier")
        print("="*60)
        print(f"Vault: {self.vault_path}")
        print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*60)
        
        # Start enabled watchers
        if enable_gmail:
            self.start_watcher(
                "Gmail Watcher",
                "gmail_watcher.py",
                [str(self.vault_path), '--interval', '120']
            )
        
        if enable_linkedin:
            self.start_watcher(
                "LinkedIn Watcher",
                "linkedin_watcher.py",
                [str(self.vault_path), '--interval', '300']
            )
        
        if enable_filesystem:
            self.start_watcher(
                "File System Watcher",
                "filesystem_watcher.py",
                [str(self.vault_path), '--interval', '30']
            )
        
        # Start orchestrator
        self.start_orchestrator(orchestrator_interval)
        
        print("\n✅ All components started!")
        print("\n📋 Running Components:")
        if enable_gmail:
            print("  ✓ Gmail Watcher (checks every 2 minutes)")
        if enable_linkedin:
            print("  ✓ LinkedIn Watcher (checks every 5 minutes)")
        if enable_filesystem:
            print("  ✓ File System Watcher (checks every 30 seconds)")
        print(f"  ✓ Orchestrator (processes every {orchestrator_interval} seconds)")
        print("\nPress Ctrl+C to stop all processes\n")
        
        # Keep running until interrupted
        try:
            while self.running:
                time.sleep(1)
                
                # Check if any process died
                for proc in self.processes:
                    if proc.poll() is not None:
                        print(f"\n⚠️  Process exited: {proc.args}")
                        
        except KeyboardInterrupt:
            self._signal_handler(None, None)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='AI Employee - Run all watchers and orchestrator'
    )
    parser.add_argument(
        'vault_path',
        type=str,
        help='Path to the Obsidian vault root'
    )
    parser.add_argument(
        '--no-gmail',
        action='store_true',
        help='Disable Gmail Watcher'
    )
    parser.add_argument(
        '--no-filesystem',
        action='store_true',
        help='Disable File System Watcher'
    )
    parser.add_argument(
        '--linkedin',
        action='store_true',
        help='Enable LinkedIn Watcher (disabled by default)'
    )
    parser.add_argument(
        '--interval',
        type=int,
        default=60,
        help='Orchestrator check interval in seconds (default: 60)'
    )
    
    args = parser.parse_args()
    
    runner = AIEmployeeRunner(args.vault_path)
    runner.run(
        enable_gmail=not args.no_gmail,
        enable_linkedin=args.linkedin,
        enable_filesystem=not args.no_filesystem,
        orchestrator_interval=args.interval
    )


if __name__ == '__main__':
    main()
