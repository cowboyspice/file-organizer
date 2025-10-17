# 📁 Interactive File Organizer

A Python script that helps you organize messy folders by presenting files one at a time and letting you choose where they belong.

## ✨ Features

- **Interactive**: Shows each file with details and lets you decide where it goes
- **Customizable categories**: Start with defaults (Documents, Images, Archives, Misc) and add your own on the fly
- **Safe**: Won't overwrite existing files - automatically renames duplicates
- **Logged**: Keeps a CSV record of all your decisions
- **Dry run mode**: Preview what will happen without actually moving files

## 🚀 Quick Start

### Basic Usage

Navigate to the project folder and run:

```bash
cd ~/Projects/file-organizer
python3 organizer.py
```

This will organize files in your Downloads folder by default.

### Organize a Different Folder

```bash
python3 organizer.py --path ~/Desktop
```

### Test First (Dry Run)

See what would happen without actually moving files:

```bash
python3 organizer.py --dry-run
```

## 🎮 How It Works

1. The script shows you one file at a time with its details
2. You choose from a menu:
   - **1-4**: Move to a category (Documents, Images, etc.)
   - **s**: Skip this file
   - **n**: Create a new category
   - **q**: Quit

3. Files are moved to `~/Downloads/Organized/[Category]/`
4. All decisions are logged to `logs/decisions.csv`

## 📂 File Structure

```
file-organizer/
├── organizer.py           # Main script
├── config/
│   └── categories.json    # Your categories (editable)
├── logs/
│   └── decisions.csv      # Log of all file movements
└── README.md
```

## ⚙️ Configuration

Edit `config/categories.json` to change default categories:

```json
{
    "base_destination": "Organized",
    "categories": [
        "Documents",
        "Images", 
        "Archives",
        "Misc"
    ]
}
```

## 📝 Command Line Options

- `--path PATH`: Folder to organize (default: ~/Downloads)
- `--config PATH`: Config file location (default: ./config/categories.json)
- `--log-file PATH`: Log file location (default: ./logs/decisions.csv)
- `--dry-run`: Preview mode - don't actually move files

## 🔮 Future Ideas

- Auto-suggest categories based on file type
- Batch operations for similar files
- Undo last move
- Preview files before deciding
- Better UI with colors and progress bars

## 📋 Requirements

- Python 3.6+
- No external dependencies - uses only Python standard library

## 💡 Tips

- Start with a test folder first to get comfortable
- Use dry-run mode to preview before organizing important folders
- Check the CSV log to see what was moved where
- Add custom categories as you go - they'll be remembered for next time