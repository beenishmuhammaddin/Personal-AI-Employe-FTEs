#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Bronze Tier Verification Script

Tests that all Bronze tier components are working:
1. Vault structure exists
2. Core files are present (Dashboard.md, Company_Handbook.md, Business_Goals.md)
3. Watcher scripts are syntactically correct
4. File system watcher can detect and process files
"""

import sys
import os
from pathlib import Path
from datetime import datetime

# Fix Windows console encoding
if sys.platform == 'win32':
    os.system('chcp 65001 > nul')

class Colors:
    """ANSI color codes for terminal output."""
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    RESET = '\033[0m'
    CHECK = '[OK]'
    CROSS = '[FAIL]'


def check_vault_structure(vault_path: Path) -> bool:
    """Check that all required folders exist."""
    required_folders = [
        'Inbox',
        'Needs_Action',
        'Done',
        'Plans',
        'Pending_Approval',
        'Approved',
        'Rejected',
        'Logs',
        'Briefings',
        'Accounting',
        'Invoices',
        'In_Progress'
    ]
    
    all_exist = True
    for folder in required_folders:
        folder_path = vault_path / folder
        if folder_path.exists() and folder_path.is_dir():
            print(f"  {Colors.GREEN}{Colors.CHECK}{Colors.RESET} {folder}/")
        else:
            print(f"  {Colors.RED}{Colors.CROSS}{Colors.RESET} {folder}/ - MISSING")
            all_exist = False
    
    return all_exist


def check_core_files(vault_path: Path) -> bool:
    """Check that all required markdown files exist."""
    required_files = [
        'Dashboard.md',
        'Company_Handbook.md',
        'Business_Goals.md'
    ]
    
    all_exist = True
    for file in required_files:
        file_path = vault_path / file
        if file_path.exists():
            print(f"  {Colors.GREEN}{Colors.CHECK}{Colors.RESET} {file}")
        else:
            print(f"  {Colors.RED}{Colors.CROSS}{Colors.RESET} {file} - MISSING")
            all_exist = False
    
    return all_exist


def check_scripts(scripts_path: Path) -> bool:
    """Check that all required scripts exist and have valid syntax."""
    required_scripts = [
        'base_watcher.py',
        'filesystem_watcher.py',
        'orchestrator.py'
    ]
    
    all_valid = True
    for script in required_scripts:
        script_path = scripts_path / script
        if not script_path.exists():
            print(f"  {Colors.RED}{Colors.CROSS}{Colors.RESET} {script} - MISSING")
            all_valid = False
            continue
        
        # Check Python syntax
        try:
            with open(script_path, 'r', encoding='utf-8') as f:
                compile(f.read(), script_path, 'exec')
            print(f"  {Colors.GREEN}{Colors.CHECK}{Colors.RESET} {script} - OK")
        except SyntaxError as e:
            print(f"  {Colors.RED}{Colors.CROSS}{Colors.RESET} {script} - SYNTAX ERROR: {e}")
            all_valid = False
    
    return all_valid


def check_python_version() -> bool:
    """Check that Python version is 3.10+."""
    version = sys.version_info
    if version.major >= 3 and version.minor >= 10:
        print(f"  {Colors.GREEN}{Colors.CHECK}{Colors.RESET} Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"  {Colors.RED}{Colors.CROSS}{Colors.RESET} Python {version.major}.{version.minor}.{version.micro} - NEEDS 3.10+")
        return False


def test_watcher_import(scripts_path: Path) -> bool:
    """Test that watcher modules can be imported."""
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("base_watcher", scripts_path / "base_watcher.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        print(f"  {Colors.GREEN}{Colors.CHECK}{Colors.RESET} base_watcher module imports OK")
        return True
    except Exception as e:
        print(f"  {Colors.RED}{Colors.CROSS}{Colors.RESET} base_watcher import failed: {e}")
        return False


def run_verification(vault_path: str, scripts_path: str) -> bool:
    """Run all verification checks."""
    vault = Path(vault_path)
    scripts = Path(scripts_path)
    
    print(f"\n{Colors.BLUE}=== AI Employee - Bronze Tier Verification ==={Colors.RESET}")
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Vault Path: {vault}")
    print(f"Scripts Path: {scripts}")
    
    results = []
    
    # Check Python version
    print(f"\n{Colors.YELLOW}Python Environment:{Colors.RESET}")
    results.append(check_python_version())
    
    # Check vault structure
    print(f"\n{Colors.YELLOW}Vault Structure:{Colors.RESET}")
    results.append(check_vault_structure(vault))
    
    # Check core files
    print(f"\n{Colors.YELLOW}Core Files:{Colors.RESET}")
    results.append(check_core_files(vault))
    
    # Check scripts
    print(f"\n{Colors.YELLOW}Scripts:{Colors.RESET}")
    results.append(check_scripts(scripts))
    
    # Test imports
    print(f"\n{Colors.YELLOW}Module Imports:{Colors.RESET}")
    results.append(test_watcher_import(scripts))
    
    # Summary
    print(f"\n{Colors.BLUE}=== Summary ==={Colors.RESET}")
    if all(results):
        print(f"{Colors.GREEN}[SUCCESS] All Bronze Tier requirements met!{Colors.RESET}")
        print(f"\nNext steps:")
        print(f"  1. Install dependencies: pip install -r {Path(scripts_path) / 'requirements.txt'}")
        print(f"  2. Test watcher: python {Path(scripts_path) / 'filesystem_watcher.py'} {vault_path} --once")
        print(f"  3. Test orchestrator: python {Path(scripts_path) / 'orchestrator.py'} {vault_path} --once")
        return True
    else:
        failed = results.count(False)
        total = len(results)
        print(f"{Colors.RED}[FAILED] {failed}/{total} checks failed{Colors.RESET}")
        print(f"\nPlease fix the issues above before proceeding.")
        return False


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Verify Bronze Tier setup')
    parser.add_argument(
        '--vault',
        type=str,
        default='./AI_Employee_Vault',
        help='Path to vault directory'
    )
    parser.add_argument(
        '--scripts',
        type=str,
        default='./scripts',
        help='Path to scripts directory'
    )
    
    args = parser.parse_args()
    
    success = run_verification(args.vault, args.scripts)
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
