#!/usr/bin/env python3
"""
Interactive File Organizer

This script helps you organize files by presenting them one at a time
and letting you choose which category folder to move them to.
"""

import argparse
import csv
import datetime
import json
import mimetypes
import os
import shutil
import sys
from pathlib import Path


def load_config(config_path: Path) -> dict:
    """Load categories from JSON config file. Create default if missing."""
    if not config_path.exists():
        # Create default config
        default_config = {
            "base_destination": "Organized",
            "categories": ["Documents", "Images", "Archives", "Misc"]
        }
        config_path.parent.mkdir(parents=True, exist_ok=True)
        with open(config_path, 'w') as f:
            json.dump(default_config, f, indent=4)
        return default_config
    
    with open(config_path, 'r') as f:
        return json.load(f)


def save_config(config_path: Path, data: dict) -> None:
    """Save updated config back to JSON file."""
    with open(config_path, 'w') as f:
        json.dump(data, f, indent=4)


def discover_files(target_dir: Path):
    """Yield regular files (skip hidden), sorted by modified time (newest first)."""
    try:
        items = [p for p in target_dir.iterdir() 
                if p.is_file() and not p.name.startswith('.')]
        # Sort by modified time, newest first
        items.sort(key=lambda p: p.stat().st_mtime, reverse=True)
        for p in items:
            yield p
    except PermissionError:
        print(f"Permission denied accessing {target_dir}")
        return


def human_size(num_bytes: int) -> str:
    """Convert bytes to human-readable format."""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if num_bytes < 1024.0:
            return f"{num_bytes:.1f} {unit}"
        num_bytes /= 1024.0
    return f"{num_bytes:.1f} PB"


def file_info(path: Path) -> dict:
    """Get file information as a dictionary."""
    stat = path.stat()
    mime_type, _ = mimetypes.guess_type(str(path))
    
    return {
        'name': path.name,
        'size_bytes': stat.st_size,
        'size_human': human_size(stat.st_size),
        'mime_type': mime_type or 'unknown',
        'modified_dt': datetime.datetime.fromtimestamp(stat.st_mtime)
    }


def ensure_dir(p: Path) -> None:
    """Create directory if it doesn't exist."""
    p.mkdir(parents=True, exist_ok=True)


def unique_destination(dest_dir: Path, name: str) -> Path:
    """Generate unique filename if name already exists."""
    dest = dest_dir / name
    if not dest.exists():
        return dest
    
    # Split name and extension
    stem = dest.stem
    suffix = dest.suffix
    counter = 1
    
    while True:
        new_name = f"{stem} ({counter}){suffix}"
        dest = dest_dir / new_name
        if not dest.exists():
            return dest
        counter += 1


def log_decision(log_file: Path, row: dict) -> None:
    """Append decision to CSV log file."""
    # Ensure log directory exists
    log_file.parent.mkdir(parents=True, exist_ok=True)
    
    # Check if file exists to determine if we need headers
    file_exists = log_file.exists()
    
    with open(log_file, 'a', newline='') as f:
        fieldnames = ['timestamp', 'action', 'src', 'dest', 
                     'category', 'size_bytes', 'mime_type']
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        
        if not file_exists:
            writer.writeheader()
        
        writer.writerow(row)


def prompt_user(categories: list[str]) -> str:
    """Show menu and get user choice."""
    print("\nChoose an action:")
    for i, cat in enumerate(categories, 1):
        # Show nested categories with indentation
        if '/' in cat:
            parts = cat.split('/')
            display = '  ' * (len(parts) - 1) + '→ ' + parts[-1]
            print(f"  {i}) {display} ({cat})")
        else:
            print(f"  {i}) {cat}")
    print("  p) Preview this file (macOS Quick Look)")
    print("  r) Rename this file")
    print("  s) Skip this file")
    print("  n) Create new category")
    print("  q) Quit")
    
    return input("\nYour choice: ").strip().lower()


def display_file_info(info: dict, path: Path):
    """Display file information in a clean format."""
    print("\n" + "="*50)
    print(f"📄 Name: {info['name']}")
    print(f"📊 Size: {info['size_human']}")
    print(f"🏷️  Type: {info['mime_type']}")
    print(f"📅 Modified: {info['modified_dt'].strftime('%Y-%m-%d %H:%M')}")
    print(f"📍 Path: {path}")
    print("="*50)


def main():
    """Main function to run the file organizer."""
    # Parse command-line arguments
    parser = argparse.ArgumentParser(description='Organize files interactively')
    parser.add_argument('--path', type=str, 
                       default=str(Path.home() / 'Downloads'),
                       help='Path to folder to organize')
    parser.add_argument('--config', type=str,
                       default='./config/categories.json',
                       help='Path to categories config file')
    parser.add_argument('--log-file', type=str,
                       default='./logs/decisions.csv',
                       help='Path to decision log CSV file')
    parser.add_argument('--dry-run', action='store_true',
                       help='Preview actions without moving files')
    
    args = parser.parse_args()
    
    # Convert paths
    target_dir = Path(args.path).expanduser().resolve()
    config_path = Path(args.config).resolve()
    log_file = Path(args.log_file).resolve()
    
    # Validate target directory
    if not target_dir.exists():
        print(f"Error: Directory {target_dir} does not exist")
        sys.exit(1)
    
    if not target_dir.is_dir():
        print(f"Error: {target_dir} is not a directory")
        sys.exit(1)
    
    # Load configuration
    config = load_config(config_path)
    categories = config['categories']
    base_dest = config['base_destination']
    
    print(f"\n🗂️  File Organizer {'(DRY RUN)' if args.dry_run else ''}")
    print(f"📁 Organizing: {target_dir}")
    print(f"🎯 Destination: {target_dir / base_dest}")
    
    # Process files
    file_count = 0
    moved_count = 0
    skipped_count = 0
    
    for file_path in discover_files(target_dir):
        # Skip files already in organized folder
        if base_dest in file_path.parts:
            continue
            
        file_count += 1
        info = file_info(file_path)
        
        # Display file information
        display_file_info(info, file_path)
        
        while True:
            choice = prompt_user(categories)
            
            # Handle quit
            if choice == 'q':
                print(f"\n👋 Quitting. Processed {file_count} files:")
                print(f"   ✅ Moved: {moved_count}")
                print(f"   ⏭️  Skipped: {skipped_count}")
                sys.exit(0)
            
            # Handle preview (macOS Quick Look)
            elif choice == 'p':
                import subprocess
                try:
                    print("👁️  Opening Quick Look preview...")
                    subprocess.run(['qlmanage', '-p', str(file_path)], 
                                 capture_output=True, text=True)
                except Exception as e:
                    print(f"⚠️  Could not preview: {e}")
                continue
            
            # Handle skip
            elif choice == 's':
                print("⏭️  Skipping file")
                skipped_count += 1
                log_decision(log_file, {
                    'timestamp': datetime.datetime.now().isoformat(),
                    'action': 'skip',
                    'src': str(file_path),
                    'dest': '',
                    'category': '',
                    'size_bytes': info['size_bytes'],
                    'mime_type': info['mime_type']
                })
                break
            
            # Handle rename
            elif choice == 'r':
                current_name = file_path.name
                print(f"Current name: {current_name}")
                new_name = input("Enter new name (or press Enter to keep current): ").strip()
                if new_name and new_name != current_name:
                    new_path = file_path.parent / new_name
                    if new_path.exists():
                        print(f"⚠️  A file named '{new_name}' already exists")
                    else:
                        try:
                            file_path.rename(new_path)
                            file_path = new_path
                            info = file_info(file_path)  # Update info with new name
                            print(f"✅ Renamed to: {new_name}")
                        except Exception as e:
                            print(f"❌ Could not rename: {e}")
                continue
            
            # Handle new category
            elif choice == 'n':
                print("\n📁 Create new category:")
                print("  Examples:")
                print("    • Simple: 'Invoices'")
                print("    • Nested: 'WRLD.Tech/Clients/Apple'")
                print("    • Deep: 'Audio Samples/Drums/Kicks/808'")
                new_cat = input("\nEnter category path: ").strip()
                if new_cat and new_cat not in categories:
                    categories.append(new_cat)
                    # Sort categories to group nested ones
                    categories.sort()
                    config['categories'] = categories
                    save_config(config_path, config)
                    print(f"✨ Added new category: {new_cat}")
                elif new_cat in categories:
                    print(f"⚠️  Category '{new_cat}' already exists")
                else:
                    print("⚠️  Category name cannot be empty")
                continue
            
            # Handle numeric choice
            elif choice.isdigit():
                idx = int(choice) - 1
                if 0 <= idx < len(categories):
                    category = categories[idx]
                    # Handle nested categories by creating nested folders
                    category_parts = category.split('/')
                    dest_dir = target_dir / base_dest
                    for part in category_parts:
                        dest_dir = dest_dir / part
                    
                    # Create destination directory
                    ensure_dir(dest_dir)
                    
                    # Get unique destination path
                    dest_path = unique_destination(dest_dir, file_path.name)
                    
                    if args.dry_run:
                        print(f"🔍 [DRY RUN] Would move to: {dest_path}")
                    else:
                        try:
                            shutil.move(str(file_path), str(dest_path))
                            print(f"✅ Moved to: {dest_path}")
                            moved_count += 1
                        except Exception as e:
                            print(f"❌ Error moving file: {e}")
                            log_decision(log_file, {
                                'timestamp': datetime.datetime.now().isoformat(),
                                'action': 'error',
                                'src': str(file_path),
                                'dest': str(dest_path),
                                'category': category,
                                'size_bytes': info['size_bytes'],
                                'mime_type': info['mime_type']
                            })
                            break
                    
                    # Log the decision
                    log_decision(log_file, {
                        'timestamp': datetime.datetime.now().isoformat(),
                        'action': 'move' if not args.dry_run else 'dry_run',
                        'src': str(file_path),
                        'dest': str(dest_path),
                        'category': category,
                        'size_bytes': info['size_bytes'],
                        'mime_type': info['mime_type']
                    })
                    break
                else:
                    print("⚠️  Invalid choice. Please try again.")
            else:
                print("⚠️  Invalid choice. Please try again.")
    
    # Final summary
    print(f"\n✨ Done! Processed {file_count} files:")
    print(f"   ✅ Moved: {moved_count}")
    print(f"   ⏭️  Skipped: {skipped_count}")
    
    if file_count == 0:
        print("\n📭 No files found to organize!")


if __name__ == "__main__":
    main()