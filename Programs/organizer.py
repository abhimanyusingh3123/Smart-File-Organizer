
import shutil
import json
from pathlib import Path

from config import get_category


HISTORY_FILE_NAME = ".smart_file_organizer_history.json"


def organize_files(source_folder):
    """
    Organize files into category folders
    and permanently save undo history.
    """

    source_path = Path(source_folder)

    if not source_path.exists() or not source_path.is_dir():
        raise ValueError("Invalid folder path.")

    history_file = source_path / HISTORY_FILE_NAME

    results = {
        "moved": 0,
        "skipped": 0,
        "errors": []
    }

    operations = []

    # Save an empty history for this new run
    with open(history_file, "w", encoding="utf-8") as file:
        json.dump(operations, file, indent=4)

    for file_path in source_path.iterdir():

        # Skip folders and hidden files
        if not file_path.is_file() or file_path.name.startswith("."):
            continue

        try:
            category = get_category(file_path)

            category_folder = source_path / category
            category_folder.mkdir(exist_ok=True)

            destination = category_folder / file_path.name

            # Never overwrite existing files
            if destination.exists():
                results["skipped"] += 1
                continue

            # Move file
            shutil.move(str(file_path), str(destination))

            # Record movement
            operations.append({
                "original": str(file_path),
                "destination": str(destination)
            })

            # Save history after each successful move
            with open(history_file, "w", encoding="utf-8") as file:
                json.dump(operations, file, indent=4)

            results["moved"] += 1

        except (OSError, shutil.Error) as error:
            results["errors"].append(
                f"{file_path.name}: {error}"
            )

    return results


def undo_organization(source_folder):
    """
    Restore files using permanently saved history.
    """

    source_path = Path(source_folder)

    if not source_path.exists() or not source_path.is_dir():
        raise ValueError("Invalid folder path.")

    history_file = source_path / HISTORY_FILE_NAME

    results = {
        "restored": 0,
        "errors": []
    }

    if not history_file.exists():
        results["errors"].append(
            "No previous organization history found."
        )
        return results

    try:
        with open(history_file, "r", encoding="utf-8") as file:
            operations = json.load(file)

    except (OSError, json.JSONDecodeError) as error:
        results["errors"].append(
            f"Could not read history: {error}"
        )
        return results

    remaining_operations = []

    # Restore in reverse order
    for item in reversed(operations):

        original = Path(item["original"])
        destination = Path(item["destination"])

        try:
            # File already missing from organized location
            if not destination.exists():
                continue

            # Never overwrite an existing original file
            if original.exists():
                results["errors"].append(
                    f"{original.name}: Original file already exists."
                )
                remaining_operations.append(item)
                continue

            shutil.move(str(destination), str(original))
            results["restored"] += 1

        except (OSError, shutil.Error) as error:
            results["errors"].append(
                f"{destination.name}: {error}"
            )
            remaining_operations.append(item)

    # Keep history for any files that could not be restored
    remaining_operations.reverse()

    try:
        if remaining_operations:
            with open(history_file, "w", encoding="utf-8") as file:
                json.dump(remaining_operations, file, indent=4)
        else:
            history_file.unlink(missing_ok=True)

    except OSError as error:
        results["errors"].append(
            f"Could not update history: {error}"
        )

    return results

import hashlib


def find_duplicate_files(source_folder):
    """
    Find duplicate files using SHA-256 hash.
    Does not delete or move any files.
    """

    source_path = Path(source_folder)

    if not source_path.exists() or not source_path.is_dir():
        raise ValueError("Invalid folder path.")

    file_groups = {}
    errors = []

    for file_path in source_path.rglob("*"):

        if not file_path.is_file():
            continue

        # Ignore hidden files and organizer history
        if file_path.name.startswith("."):
            continue

        try:
            file_size = file_path.stat().st_size

            file_hash = hashlib.sha256()

            with open(file_path, "rb") as file:
                for chunk in iter(lambda: file.read(1024 * 1024), b""):
                    file_hash.update(chunk)

            hash_value = file_hash.hexdigest()

            key = (file_size, hash_value)

            file_groups.setdefault(key, []).append(str(file_path))

        except OSError as error:
            errors.append(f"{file_path.name}: {error}")

    duplicates = []

    for files in file_groups.values():

        if len(files) > 1:
            duplicates.append({
                "files": files,
                "count": len(files)
            })

    return {
        "duplicate_groups": duplicates,
        "total_duplicate_groups": len(duplicates),
        "total_duplicate_files": sum(
            group["count"] - 1 for group in duplicates
        ),
        "errors": errors
    }
