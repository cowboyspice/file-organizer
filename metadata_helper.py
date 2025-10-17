#!/usr/bin/env python3
"""
Metadata Helper - Edit file metadata on macOS

This script helps you edit file metadata like:
- Finder comments
- Tags
- Creation/modification dates
"""

import subprocess
import argparse
from pathlib import Path
from datetime import datetime


def set_finder_comment(file_path: Path, comment: str):
    """Set Finder comment for a file using AppleScript."""
    script = f'''
    tell application "Finder"
        set comment of (POSIX file "{file_path}" as alias) to "{comment}"
    end tell
    '''
    subprocess.run(['osascript', '-e', script], capture_output=True)
    print(f"✅ Set Finder comment: {comment}")


def add_finder_tags(file_path: Path, tags: list):
    """Add Finder tags to a file."""
    # Colors: Red, Orange, Yellow, Green, Blue, Purple, Gray
    tag_str = ','.join(tags)
    subprocess.run(['xattr', '-w', 'com.apple.metadata:_kMDItemUserTags', 
                   f'({tag_str})', str(file_path)], capture_output=True)
    print(f"✅ Added tags: {', '.join(tags)}")


def set_file_dates(file_path: Path, date_str: str = None):
    """Set creation and modification dates using touch command."""
    if date_str:
        # Format: YYYYMMDDHHMM
        subprocess.run(['touch', '-t', date_str, str(file_path)])
        print(f"✅ Set file date to: {date_str}")


def remove_metadata(file_path: Path):
    """Remove extended attributes (metadata) from a file."""
    subprocess.run(['xattr', '-c', str(file_path)])
    print("✅ Removed extended attributes")


def show_metadata(file_path: Path):
    """Display current metadata for a file."""
    print(f"\n📋 Metadata for: {file_path.name}")
    print("=" * 50)
    
    # Get basic info
    stat = file_path.stat()
    print(f"Size: {stat.st_size:,} bytes")
    print(f"Created: {datetime.fromtimestamp(stat.st_birthtime)}")
    print(f"Modified: {datetime.fromtimestamp(stat.st_mtime)}")
    
    # Get extended attributes
    result = subprocess.run(['xattr', '-l', str(file_path)], 
                          capture_output=True, text=True)
    if result.stdout:
        print(f"\nExtended Attributes:")
        print(result.stdout)
    
    # Get Finder comment
    script = f'''
    tell application "Finder"
        get comment of (POSIX file "{file_path}" as alias)
    end tell
    '''
    result = subprocess.run(['osascript', '-e', script], 
                          capture_output=True, text=True)
    if result.stdout.strip():
        print(f"Finder Comment: {result.stdout.strip()}")


def batch_rename_pattern(directory: Path, pattern: str, replacement: str):
    """Batch rename files matching a pattern."""
    count = 0
    for file_path in directory.iterdir():
        if file_path.is_file() and pattern in file_path.name:
            new_name = file_path.name.replace(pattern, replacement)
            new_path = file_path.parent / new_name
            if not new_path.exists():
                file_path.rename(new_path)
                print(f"✅ Renamed: {file_path.name} → {new_name}")
                count += 1
    print(f"\n📊 Renamed {count} files")


def main():
    parser = argparse.ArgumentParser(description='Edit file metadata on macOS')
    parser.add_argument('file', type=str, help='Path to file')
    parser.add_argument('--comment', type=str, help='Set Finder comment')
    parser.add_argument('--tags', type=str, help='Add Finder tags (comma-separated)')
    parser.add_argument('--date', type=str, help='Set file date (YYYYMMDDHHMM)')
    parser.add_argument('--clear', action='store_true', help='Clear metadata')
    parser.add_argument('--show', action='store_true', help='Show current metadata')
    
    args = parser.parse_args()
    file_path = Path(args.file).resolve()
    
    if not file_path.exists():
        print(f"❌ File not found: {file_path}")
        return
    
    if args.show or not any([args.comment, args.tags, args.date, args.clear]):
        show_metadata(file_path)
    
    if args.comment:
        set_finder_comment(file_path, args.comment)
    
    if args.tags:
        tags = [tag.strip() for tag in args.tags.split(',')]
        add_finder_tags(file_path, tags)
    
    if args.date:
        set_file_dates(file_path, args.date)
    
    if args.clear:
        remove_metadata(file_path)


if __name__ == "__main__":
    main()