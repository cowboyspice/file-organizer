#!/usr/bin/env python3
"""
Interactive File Browser & Organizer
Navigate folders in real-time and organize as you go
"""

import os
import shutil
from pathlib import Path
import subprocess
from datetime import datetime


class InteractiveBrowser:
    def __init__(self, start_path=None):
        self.current_path = Path(start_path or Path.home()).resolve()
        self.clipboard = None  # For cut/copy operations
        self.clipboard_action = None  # 'cut' or 'copy'
    
    def clear_screen(self):
        """Clear the terminal screen."""
        os.system('clear')
    
    def show_current_location(self):
        """Display current location with breadcrumbs."""
        print("\n" + "=" * 60)
        print("📍 Current Location:")
        
        # Show path as breadcrumbs
        parts = self.current_path.parts
        if len(parts) > 5:
            print(f"  {parts[0]} / ... / {' / '.join(parts[-3:])}")
        else:
            print(f"  {str(self.current_path)}")
        
        print("=" * 60)
    
    def list_contents(self):
        """List contents of current directory."""
        try:
            items = list(self.current_path.iterdir())
            
            # Separate folders and files
            folders = sorted([p for p in items if p.is_dir() and not p.name.startswith('.')])
            files = sorted([p for p in items if p.is_file() and not p.name.startswith('.')])
            
            print("\n📁 FOLDERS:")
            if folders:
                for i, folder in enumerate(folders[:15], 1):
                    print(f"  {i:2}. 📁 {folder.name}")
                if len(folders) > 15:
                    print(f"      ... and {len(folders) - 15} more folders")
            else:
                print("  (no folders)")
            
            print("\n📄 FILES:")
            if files:
                for i, file in enumerate(files[:15], 1):
                    size = file.stat().st_size
                    size_str = self.human_size(size)
                    # Get file icon based on extension
                    icon = self.get_file_icon(file)
                    print(f"  {i:2}. {icon} {file.name} ({size_str})")
                if len(files) > 15:
                    print(f"      ... and {len(files) - 15} more files")
            else:
                print("  (no files)")
            
            return folders, files
            
        except PermissionError:
            print("⚠️  Permission denied to access this folder")
            return [], []
    
    def get_file_icon(self, file):
        """Get icon based on file type."""
        ext = file.suffix.lower()
        icons = {
            '.pdf': '📕',
            '.doc': '📝', '.docx': '📝',
            '.xls': '📊', '.xlsx': '📊',
            '.ppt': '📊', '.pptx': '📊',
            '.jpg': '🖼️', '.jpeg': '🖼️', '.png': '🖼️', '.gif': '🖼️',
            '.mp3': '🎵', '.wav': '🎵', '.m4a': '🎵', '.aiff': '🎵',
            '.mp4': '🎬', '.mov': '🎬', '.avi': '🎬',
            '.zip': '📦', '.rar': '📦', '.7z': '📦',
            '.py': '🐍', '.js': '📜', '.html': '🌐', '.css': '🎨',
        }
        return icons.get(ext, '📄')
    
    def human_size(self, bytes):
        """Convert bytes to human readable size."""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if bytes < 1024.0:
                return f"{bytes:.1f}{unit}"
            bytes /= 1024.0
        return f"{bytes:.1f}TB"
    
    def show_menu(self):
        """Display action menu."""
        print("\n" + "-" * 60)
        print("🎮 NAVIGATION:")
        print("  ↑  Go up to parent folder")
        print("  #  Enter folder number")
        print("  g  Go to specific path")
        
        print("\n🛠️  FILE ACTIONS:")
        print("  m# Move file # to...")
        print("  r# Rename file #")
        print("  d# Delete file #")
        print("  p# Preview file # (Quick Look)")
        
        print("\n📁 FOLDER ACTIONS:")
        print("  n  Create new folder here")
        print("  o  Open in Finder")
        
        if self.clipboard:
            action = "Cut" if self.clipboard_action == "cut" else "Copied"
            print(f"\n📋 Clipboard: {action} '{self.clipboard.name}'")
            print("  v  Paste here")
        
        print("\n  q  Quit")
        print("-" * 60)
    
    def go_up(self):
        """Navigate to parent directory."""
        if self.current_path.parent != self.current_path:
            self.current_path = self.current_path.parent
            return True
        print("⚠️  Already at root directory")
        return False
    
    def go_to_folder(self, folders, index):
        """Navigate into a folder."""
        if 0 <= index < len(folders):
            # Navigate INTO the folder (don't replace the whole path)
            self.current_path = self.current_path / folders[index].name
            return True
        print("⚠️  Invalid folder number")
        return False
    
    def create_folder(self):
        """Create a new folder in current directory."""
        name = input("\n📁 New folder name: ").strip()
        if name:
            new_path = self.current_path / name
            if new_path.exists():
                print(f"⚠️  '{name}' already exists")
            else:
                try:
                    new_path.mkdir()
                    print(f"✅ Created folder: {name}")
                    return True
                except Exception as e:
                    print(f"❌ Error: {e}")
        return False
    
    def move_file(self, files, index):
        """Move a file to another location."""
        if 0 <= index < len(files):
            file = files[index]
            print(f"\n📦 Moving: {file.name}")
            print("Enter destination path (or folder name for current directory):")
            dest = input("Destination: ").strip()
            
            if dest:
                # If it's just a folder name, assume it's in current directory
                if '/' not in dest:
                    dest_path = self.current_path / dest
                else:
                    dest_path = Path(dest).expanduser().resolve()
                
                # Create destination if it doesn't exist
                if not dest_path.exists():
                    create = input(f"Create '{dest_path}'? (y/n): ").lower()
                    if create == 'y':
                        dest_path.mkdir(parents=True, exist_ok=True)
                    else:
                        return False
                
                # Move the file
                try:
                    if dest_path.is_dir():
                        new_path = dest_path / file.name
                    else:
                        new_path = dest_path
                    
                    shutil.move(str(file), str(new_path))
                    print(f"✅ Moved to: {new_path}")
                    return True
                except Exception as e:
                    print(f"❌ Error: {e}")
        else:
            print("⚠️  Invalid file number")
        return False
    
    def rename_file(self, files, index):
        """Rename a file."""
        if 0 <= index < len(files):
            file = files[index]
            print(f"\n✏️  Current name: {file.name}")
            new_name = input("New name: ").strip()
            
            if new_name and new_name != file.name:
                new_path = file.parent / new_name
                if new_path.exists():
                    print(f"⚠️  '{new_name}' already exists")
                else:
                    try:
                        file.rename(new_path)
                        print(f"✅ Renamed to: {new_name}")
                        return True
                    except Exception as e:
                        print(f"❌ Error: {e}")
        else:
            print("⚠️  Invalid file number")
        return False
    
    def preview_file(self, files, index):
        """Preview file with Quick Look."""
        if 0 <= index < len(files):
            file = files[index]
            try:
                print(f"👁️  Opening preview for: {file.name}")
                subprocess.run(['qlmanage', '-p', str(file)], 
                             capture_output=True, text=True)
            except Exception as e:
                print(f"⚠️  Could not preview: {e}")
        else:
            print("⚠️  Invalid file number")
    
    def open_in_finder(self):
        """Open current directory in Finder."""
        subprocess.run(['open', str(self.current_path)])
        print("📂 Opened in Finder")
    
    def run(self):
        """Main interaction loop."""
        while True:
            self.clear_screen()
            self.show_current_location()
            folders, files = self.list_contents()
            self.show_menu()
            
            choice = input("\n👉 Your choice: ").strip().lower()
            
            if choice == 'q':
                print("\n👋 Goodbye!")
                break
            
            elif choice == '↑' or choice == 'up' or choice == '..':
                self.go_up()
            
            elif choice == 'n':
                self.create_folder()
                input("\nPress Enter to continue...")
            
            elif choice == 'o':
                self.open_in_finder()
                input("\nPress Enter to continue...")
            
            elif choice == 'g':
                path = input("Enter path: ").strip()
                if path:
                    new_path = Path(path).expanduser().resolve()
                    if new_path.exists() and new_path.is_dir():
                        self.current_path = new_path
                    else:
                        print("⚠️  Invalid path")
                        input("\nPress Enter to continue...")
            
            elif choice.startswith('m') and len(choice) > 1:
                try:
                    index = int(choice[1:]) - 1
                    if self.move_file(files, index):
                        input("\nPress Enter to continue...")
                except ValueError:
                    print("⚠️  Invalid file number")
                    input("\nPress Enter to continue...")
            
            elif choice.startswith('r') and len(choice) > 1:
                try:
                    index = int(choice[1:]) - 1
                    if self.rename_file(files, index):
                        input("\nPress Enter to continue...")
                except ValueError:
                    print("⚠️  Invalid file number")
                    input("\nPress Enter to continue...")
            
            elif choice.startswith('p') and len(choice) > 1:
                try:
                    index = int(choice[1:]) - 1
                    self.preview_file(files, index)
                except ValueError:
                    print("⚠️  Invalid file number")
                    input("\nPress Enter to continue...")
            
            elif choice.startswith('d') and len(choice) > 1:
                try:
                    index = int(choice[1:]) - 1
                    if 0 <= index < len(files):
                        file = files[index]
                        confirm = input(f"Delete '{file.name}'? (y/n): ").lower()
                        if confirm == 'y':
                            file.unlink()
                            print(f"✅ Deleted: {file.name}")
                    else:
                        print("⚠️  Invalid file number")
                    input("\nPress Enter to continue...")
                except ValueError:
                    print("⚠️  Invalid file number")
                    input("\nPress Enter to continue...")
            
            elif choice.isdigit():
                index = int(choice) - 1
                self.go_to_folder(folders, index)
            
            else:
                print(f"⚠️  Unknown command: {choice}")
                input("\nPress Enter to continue...")


def main():
    """Run the interactive browser."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Interactive File Browser & Organizer')
    parser.add_argument('--path', type=str, default=str(Path.home()),
                       help='Starting directory path')
    
    args = parser.parse_args()
    
    browser = InteractiveBrowser(start_path=args.path)
    browser.run()


if __name__ == "__main__":
    main()