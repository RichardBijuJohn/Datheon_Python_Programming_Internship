import os
import shutil
from pathlib import Path


FILE_CATEGORIES = {
    ".pdf": "Documents",
    ".docx": "Documents",
    ".doc": "Documents",
    ".txt": "Documents",
    ".pptx": "Documents",
    ".xlsx": "Documents",
    ".jpg": "Images",
    ".jpeg": "Images",
    ".png": "Images",
    ".gif": "Images",
    ".svg": "Images",
    ".mp4": "Videos",
    ".mkv": "Videos",
    ".avi": "Videos",
    ".zip": "Archives",
    ".rar": "Archives",
    ".7z": "Archives",
    ".tar": "Archives",
    ".py": "Code",
    ".java": "Code",
    ".cpp": "Code",
    ".html": "Code",
    ".css": "Code",
    ".js": "Code",
}

CATEGORY_FOLDERS = sorted(set(FILE_CATEGORIES.values()) | {"Others"})
ORGANIZER_FILE = Path(__file__).resolve()


def get_extension_category(filename):
    """Return the category for a filename based on its extension."""
    extension = Path(filename).suffix.lower()
    return FILE_CATEGORIES.get(extension, "Others")


def scan_directory(directory):
    """Scan direct files in a folder without entering its subdirectories."""
    scan_result = {
        "files": [],
        "scanned": 0,
        "skipped": 0,
        "errors": [],
    }

    try:
        with os.scandir(directory) as entries:
            for entry in entries:
                try:
                    if entry.is_dir(follow_symlinks=False):
                        continue
                    if not entry.is_file(follow_symlinks=False):
                        continue

                    scan_result["scanned"] += 1
                    source_path = Path(entry.path)
                    if source_path.resolve() == ORGANIZER_FILE:
                        scan_result["skipped"] += 1
                        continue

                    scan_result["files"].append(
                        {
                            "path": source_path,
                            "category": get_extension_category(entry.name),
                        }
                    )
                except OSError as error:
                    scan_result["errors"].append(
                        f"Could not inspect {entry.name}: {error}"
                    )
    except OSError as error:
        scan_result["errors"].append(f"Could not scan {directory}: {error}")

    return scan_result


def create_category_folders(directory, categories, dry_run=False):
    """Create only the needed category folders, unless this is a dry run."""
    folder_paths = {}
    created_count = 0
    errors = []

    for category in sorted(set(categories)):
        category_path = Path(directory) / category
        folder_paths[category] = category_path

        if dry_run:
            continue

        try:
            folder_existed = category_path.exists()
            os.makedirs(category_path, exist_ok=True)
            if not folder_existed:
                created_count += 1
        except OSError as error:
            errors.append(f"Could not create {category_path}: {error}")

    return folder_paths, created_count, errors


def get_unique_filename(destination_folder, filename):
    """Choose a destination name that does not overwrite an existing file."""
    destination_folder = Path(destination_folder)
    original_path = Path(filename)
    destination_path = destination_folder / original_path.name

    if not destination_path.exists():
        return destination_path

    number = 1
    while True:
        renamed_file = (
            f"{original_path.stem}_{number}{original_path.suffix}"
        )
        destination_path = destination_folder / renamed_file
        if not destination_path.exists():
            return destination_path
        number += 1


def organize_files(directory, scan_result, dry_run=False):
    """Move scanned files into category folders or report a dry run."""
    files = scan_result["files"]
    categories = [item["category"] for item in files]
    folder_paths, created_count, folder_errors = create_category_folders(
        directory, categories, dry_run
    )
    summary = {
        "scanned": scan_result["scanned"],
        "moved": 0,
        "would_move": 0,
        "skipped": scan_result["skipped"],
        "errors": list(scan_result["errors"]) + folder_errors,
        "folders_created": created_count,
        "by_category": {category: 0 for category in CATEGORY_FOLDERS},
        "dry_run": dry_run,
    }

    for item in files:
        source_path = item["path"]
        category = item["category"]
        destination_folder = folder_paths[category]
        destination_path = get_unique_filename(
            destination_folder, source_path.name
        )

        if dry_run:
            print(
                f"Would move: {source_path.name} -> "
                f"{category}\\{destination_path.name}"
            )
            summary["would_move"] += 1
            summary["by_category"][category] += 1
            continue

        if not destination_folder.is_dir():
            summary["errors"].append(
                f"Skipped {source_path.name}: its category folder is unavailable."
            )
            continue

        try:
            while True:
                destination_path = get_unique_filename(
                    destination_folder, source_path.name
                )
                try:
                    shutil.move(str(source_path), str(destination_path))
                    break
                except FileExistsError:
                    if not destination_path.exists():
                        raise

            print(
                f"Moved: {source_path.name} -> "
                f"{category}\\{destination_path.name}"
            )
            summary["moved"] += 1
            summary["by_category"][category] += 1
        except PermissionError as error:
            summary["errors"].append(
                f"Permission denied for {source_path.name}: {error}"
            )
        except FileNotFoundError as error:
            summary["errors"].append(
                f"File or folder not found for {source_path.name}: {error}"
            )
        except FileExistsError as error:
            summary["errors"].append(
                f"Could not find a free destination name for "
                f"{source_path.name}: {error}"
            )
        except OSError as error:
            summary["errors"].append(
                f"Could not move {source_path.name}: {error}"
            )

    return summary


def display_summary(summary):
    """Display a clear count of files organized and any errors."""
    print("\n" + "=" * 48)
    print("FILE ORGANIZER SUMMARY")
    print("=" * 48)
    print(f"Selected mode: {'DRY RUN' if summary['dry_run'] else 'ORGANIZE'}")
    print(f"Total files scanned: {summary['scanned']}")
    if summary["dry_run"]:
        print(f"Files that would be moved: {summary['would_move']}")
        print("Files successfully moved: 0 (dry run)")
    else:
        print(f"Files successfully moved: {summary['moved']}")
    print(f"Files skipped: {summary['skipped']}")
    print(f"Errors: {len(summary['errors'])}")
    print(f"Category folders created: {summary['folders_created']}")
    print("-" * 48)

    if summary["dry_run"]:
        print("Files by category (planned):")
    else:
        print("Files moved by category:")
    for category in CATEGORY_FOLDERS:
        print(f"  {category:<12} {summary['by_category'][category]}")

    if summary["errors"]:
        print("-" * 48)
        print("Details:")
        for error in summary["errors"]:
            print(f"  - {error}")
    print("=" * 48)


def get_confirmation(prompt):
    """Ask a clear yes/no question and return the user's answer."""
    while True:
        answer = input(prompt).strip().lower()
        if answer in {"y", "yes"}:
            return True
        elif answer in {"n", "no"}:
            return False
        else:
            print("Please enter y or n.")


def main():
    """Ask which one directory to organize, then preview and process it."""
    print("=" * 56)
    print("AUTOMATED FILE ORGANIZER".center(56))
    print("=" * 56)
    directory_text = input("Enter the directory path to organize: ").strip()
    if not directory_text:
        print("No directory path entered. Nothing was changed.")
        return

    try:
        directory = Path(directory_text).expanduser().resolve()
        if not directory.is_dir():
            print(f"That directory does not exist: {directory}")
            return
    except OSError as error:
        print(f"Could not access that directory: {error}")
        return

    print(f"\nSelected directory: {directory}")
    print("Only files directly inside this directory will be considered.")
    print("Subdirectories will not be scanned. No files will be deleted.")

    scan_result = scan_directory(directory)
    print(f"\nFiles found: {scan_result['scanned']}")
    if scan_result["skipped"]:
        print(
            "Organizer script files skipped: "
            f"{scan_result['skipped']}"
        )

    if not scan_result["files"]:
        print("No files are available to organize.")
        summary = organize_files(directory, scan_result, dry_run=True)
        display_summary(summary)
        return

    print("\nPlanned file categories:")
    for item in scan_result["files"]:
        print(
            f"  {item['path'].name} -> "
            f"{item['category']}\\{item['path'].name}"
        )

    print("\nChoose how to proceed:")
    print("1. Dry run (show planned moves only)")
    print("2. Organize files")
    print("3. Cancel")
    while True:
        choice = input("Select an option (1-3): ").strip()
        if choice in {"1", "2", "3"}:
            break
        print("Please enter 1, 2, or 3.")

    if choice == "1":
        summary = organize_files(directory, scan_result, dry_run=True)
    elif choice == "2":
        confirmed = get_confirmation(
            f"Move these files into category folders in {directory}? (y/n): "
        )
        if not confirmed:
            print("Cancelled. No files were moved.")
            return
        summary = organize_files(directory, scan_result)
    else:
        print("Cancelled. No files were moved.")
        return

    display_summary(summary)


if __name__ == "__main__":
    main()
