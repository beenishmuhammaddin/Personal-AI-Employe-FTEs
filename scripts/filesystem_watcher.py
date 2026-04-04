#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File System Watcher - Monitors a drop folder for new files.

This is the simplest watcher for the Bronze tier. It monitors a designated
"Inbox" folder and creates action files when new files are dropped in.

Usage:
    python filesystem_watcher.py /path/to/vault

Or run continuously:
    python filesystem_watcher.py /path/to/vault --interval 30
"""

import argparse
import hashlib
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional

from base_watcher import BaseWatcher

# Optional: watchdog library for efficient file system events
# Install with: pip install watchdog
WATCHDOG_AVAILABLE = False
try:
    from watchdog.observers import Observer
    from watchdog.events import FileSystemEventHandler, FileCreatedEvent
    WATCHDOG_AVAILABLE = True
except ImportError:
    pass


class FileDropItem:
    """Represents a file dropped for processing."""
    
    def __init__(self, filepath: Path):
        self.filepath = filepath
        self.name = filepath.name
        self.size = filepath.stat().st_size
        self.created = datetime.fromtimestamp(filepath.stat().st_ctime)
        self.modified = datetime.fromtimestamp(filepath.stat().st_mtime)
        self.content_hash = self._compute_hash()
    
    def _compute_hash(self) -> str:
        """Compute MD5 hash of file content for deduplication."""
        hash_md5 = hashlib.md5()
        try:
            with open(self.filepath, 'rb') as f:
                for chunk in iter(lambda: f.read(4096), b''):
                    hash_md5.update(chunk)
            return hash_md5.hexdigest()
        except Exception:
            return ''
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for action file creation."""
        return {
            'name': self.name,
            'size': self.size,
            'created': self.created.isoformat(),
            'modified': self.modified.isoformat(),
            'hash': self.content_hash,
            'path': str(self.filepath)
        }


if WATCHDOG_AVAILABLE:
    class DropFolderHandler(FileSystemEventHandler):
        """Handle file system events for the drop folder."""
        
        def __init__(self, watcher: 'FileSystemWatcher'):
            super().__init__()
            self.watcher = watcher
        
        def on_created(self, event):
            """Handle file creation events."""
            if event.is_directory:
                return
            
            filepath = Path(event.src_path)
            
            # Skip hidden files and temporary files
            if filepath.name.startswith('.') or filepath.suffix in ['.tmp', '.part', '.crdownload']:
                return
            
            self.watcher.process_file(filepath)


class FileSystemWatcher(BaseWatcher):
    """
    Watcher that monitors a drop folder for new files.
    
    When files are dropped into the Inbox folder, this watcher
    creates corresponding action files in Needs_Action.
    """
    
    def __init__(self, vault_path: str, check_interval: int = 30):
        super().__init__(vault_path, check_interval)
        self.drop_folder = self.vault_path / 'Inbox'
        self.drop_folder.mkdir(parents=True, exist_ok=True)
        
        # Track processed file hashes to avoid duplicates
        self.processed_hashes: set = set()
        
        # Load previously processed files from state file
        self._load_state()
    
    def _load_state(self):
        """Load state from disk to remember processed files."""
        state_file = self.vault_path / '.filesystem_watcher_state.json'
        if state_file.exists():
            try:
                import json
                state = json.loads(state_file.read_text())
                self.processed_hashes = set(state.get('processed_hashes', []))
                self.logger.info(f'Loaded state: {len(self.processed_hashes)} previously processed files')
            except Exception as e:
                self.logger.warning(f'Could not load state: {e}')
    
    def _save_state(self):
        """Save state to disk."""
        state_file = self.vault_path / '.filesystem_watcher_state.json'
        try:
            import json
            state = {'processed_hashes': list(self.processed_hashes)}
            state_file.write_text(json.dumps(state, indent=2))
        except Exception as e:
            self.logger.warning(f'Could not save state: {e}')
    
    def check_for_updates(self) -> List[FileDropItem]:
        """
        Check the drop folder for new files.
        
        Returns:
            List of FileDropItem objects for new files
        """
        new_items = []
        
        for filepath in self.drop_folder.iterdir():
            if filepath.is_file() and not filepath.name.startswith('.'):
                item = FileDropItem(filepath)
                
                # Skip if already processed
                if item.content_hash in self.processed_hashes:
                    continue
                
                new_items.append(item)
                self.processed_hashes.add(item.content_hash)
        
        # Save state after checking
        self._save_state()
        
        return new_items
    
    def process_file(self, filepath: Path):
        """
        Process a newly created file (called by watchdog handler).
        
        Args:
            filepath: Path to the new file
        """
        try:
            item = FileDropItem(filepath)
            
            if item.content_hash not in self.processed_hashes:
                self.processed_hashes.add(item.content_hash)
                action_file = self.create_action_file(item)
                if action_file:
                    self.logger.info(f'Processed file: {filepath.name}')
                self._save_state()
        except Exception as e:
            self.logger.error(f'Error processing file {filepath}: {e}')
    
    def create_action_file(self, item: FileDropItem) -> Optional[Path]:
        """
        Create a markdown action file for the dropped file.
        
        Args:
            item: FileDropItem to process
            
        Returns:
            Path to created action file
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        safe_name = self.sanitize_filename(item.name)
        filename = f'FILE_DROP_{timestamp}_{safe_name}.md'
        filepath = self.needs_action / filename
        
        # Determine file type for better categorization
        file_type = self._get_file_type(item.name)
        
        content = f'''---
type: file_drop
source: {item.name}
size: {self._format_size(item.size)}
dropped: {item.created.isoformat()}
content_hash: {item.content_hash}
status: pending
priority: normal
---

# File Drop for Processing

## File Details

- **Original Name:** {item.name}
- **Size:** {self._format_size(item.size)}
- **Dropped:** {item.created.strftime('%Y-%m-%d %H:%M:%S')}
- **File Type:** {file_type}

## Content

*Review the file content and take appropriate action.*

File location: `{item.filepath}`

## Suggested Actions

- [ ] Review file content
- [ ] Categorize the file
- [ ] Take necessary action
- [ ] Move original file to appropriate location
- [ ] Mark this task as complete

## Notes

*Add any notes about processing this file here.*

---

*Created by FileSystemWatcher at {self.get_timestamp()}*
'''
        
        try:
            filepath.write_text(content)
            return filepath
        except Exception as e:
            self.logger.error(f'Failed to create action file: {e}')
            return None
    
    def _get_file_type(self, filename: str) -> str:
        """Determine file type from extension."""
        extension_map = {
            '.pdf': 'PDF Document',
            '.doc': 'Word Document',
            '.docx': 'Word Document',
            '.xls': 'Excel Spreadsheet',
            '.xlsx': 'Excel Spreadsheet',
            '.csv': 'CSV Data',
            '.txt': 'Text File',
            '.md': 'Markdown',
            '.jpg': 'Image (JPEG)',
            '.jpeg': 'Image (JPEG)',
            '.png': 'Image (PNG)',
            '.gif': 'Image (GIF)',
            '.zip': 'Archive (ZIP)',
            '.rar': 'Archive (RAR)',
        }
        
        ext = Path(filename).suffix.lower()
        return extension_map.get(ext, 'Unknown')
    
    def _format_size(self, size: int) -> str:
        """Format file size in human-readable format."""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024:
                return f'{size:.1f} {unit}'
            size /= 1024
        return f'{size:.1f} TB'
    
    def run_with_watchdog(self):
        """
        Run using watchdog library for efficient file system monitoring.
        
        This is more efficient than polling and provides instant detection.
        """
        if not WATCHDOG_AVAILABLE:
            self.logger.warning('watchdog library not available, using polling mode')
            self.run()
            return
        
        self.logger.info(f'Starting {self.__class__.__name__} with watchdog')
        self.logger.info(f'Watching folder: {self.drop_folder}')
        
        event_handler = DropFolderHandler(self)
        observer = Observer()
        observer.schedule(event_handler, str(self.drop_folder), recursive=False)
        observer.start()
        
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            observer.stop()
            self.logger.info(f'{self.__class__.__name__} stopped by user')
        observer.join()


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='File System Watcher - Monitor drop folder for new files'
    )
    parser.add_argument(
        'vault_path',
        type=str,
        help='Path to the Obsidian vault root'
    )
    parser.add_argument(
        '--interval', '-i',
        type=int,
        default=30,
        help='Check interval in seconds (default: 30)'
    )
    parser.add_argument(
        '--watchdog',
        action='store_true',
        help='Use watchdog library for efficient monitoring'
    )
    
    args = parser.parse_args()
    
    watcher = FileSystemWatcher(args.vault_path, args.interval)
    
    if args.watchdog and WATCHDOG_AVAILABLE:
        watcher.run_with_watchdog()
    else:
        watcher.run()


if __name__ == '__main__':
    main()
