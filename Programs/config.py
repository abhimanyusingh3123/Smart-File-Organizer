
from pathlib import Path

# File categories and their extensions
FILE_CATEGORIES = {
    "Images": [
        ".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp"
    ],

    "Documents": [
        ".pdf", ".doc", ".docx", ".txt", ".ppt",
        ".pptx", ".xls", ".xlsx", ".csv"
    ],

    "Videos": [
        ".mp4", ".mkv", ".avi", ".mov", ".wmv"
    ],

    "Audio": [
        ".mp3", ".wav", ".aac", ".flac", ".ogg"
    ],

    "Archives": [
        ".zip", ".rar", ".7z", ".tar", ".gz"
    ],

    "Programs": [
        ".exe", ".msi", ".bat", ".py", ".js"
    ]
}

# Folder for files that don't match any category
DEFAULT_CATEGORY = "Others"

# Application settings
APP_NAME = "Smart File Organizer"
APP_VERSION = "1.0.0"

# Supported file categories
def get_category(file_path):
    extension = Path(file_path).suffix.lower()

    for category, extensions in FILE_CATEGORIES.items():
        if extension in extensions:
            return category

    return DEFAULT_CATEGORY
