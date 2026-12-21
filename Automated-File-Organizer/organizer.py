import os
import shutil
import sys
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

CATEGORY_FOLDERS = [
    "Documents",
    "Images",
    "Videos",
    "Archives",
    "Code",
    "Others",
]
ORGANIZER_FILE = Path(__file__).resolve()
COLORS = {
    "success": "32",
    "error": "31",
    "warning": "33",
    "heading": "36",
}


def color_text(text, color_name):
    """Use ANSI colors only when the current terminal supports them."""
    supports_color = (
        sys.stdout.isatty()
        and "NO_COLOR" not in os.environ
        and os.environ.get("TERM") != "dumb"
    )
    if os.name == "nt":
        supports_color = supports_color and (
            os.environ.get("WT_SESSION")
            or os.environ.get("ANSICON")
            or os.environ.get("TERM_PROGRAM") == "vscode"
            or os.environ.get("ConEmuANSI", "").upper() == "ON"
        )

    if supports_color:
        return f"\033[{COLORS[color_name]}m{text}\033[0m"
    return text


def print_heading(text, width=64):
    """Print a centered heading with a consistent separator."""
    print()
    print(color_text("=" * width, "heading"))
    print(color_text(text.center(width), "heading"))
    print(color_text("=" * width, "heading"))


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
    """Display category totals and a compact execution report."""
    print_heading("ORGANIZATION SUMMARY", width=56)

    if summary["dry_run"]:
        print(color_text("Dry run complete - no files were changed.", "warning"))
    else:
        print(color_text("Organization complete.", "success"))

    print("\nFILES BY CATEGORY")
    for category in CATEGORY_FOLDERS:
        print(f"  {category:<12} {summary['by_category'][category]:>5}")

    print("\nEXECUTION STATISTICS")
    print(f"  {'Total files scanned':<27} {summary['scanned']:>5}")
    if summary["dry_run"]:
        print(f"  {'Successfully moved':<27} {'0 (dry run)':>5}")
        print(f"  {'Files that would be moved':<27} {summary['would_move']:>5}")
    else:
        print(f"  {'Successfully moved':<27} {summary['moved']:>5}")
    print(f"  {'Skipped files':<27} {summary['skipped']:>5}")
    error_count = len(summary["errors"])
    error_color = "error" if error_count else "success"
    print(
        f"  {'Errors':<27} "
        f"{color_text(str(error_count).rjust(5), error_color)}"
    )
    print(f"  {'Category folders created':<27} {summary['folders_created']:>5}")

    if summary["errors"]:
        print("\n" + color_text("ERROR DETAILS", "error"))
        for error in summary["errors"]:
            print(f"  {color_text('-', 'error')} {error}")
    print(color_text("-" * 56, "heading"))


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
    print_heading("FILE ORGANIZER")
    print(color_text("AUTOMATED FILE MANAGEMENT UTILITY".center(64), "heading"))
    directory_text = input("Enter the directory path to organize: ").strip()
    if not directory_text:
        print(color_text("No directory path entered. Nothing was changed.", "warning"))
        return

    try:
        directory = Path(directory_text).expanduser().resolve()
        if not directory.is_dir():
            print(color_text(f"Directory not found: {directory}", "error"))
            return
    except OSError as error:
        print(color_text(f"Could not access that directory: {error}", "error"))
        return

    print("\nSelected directory")
    print(f"  {directory}")
    print("Only direct files are considered; subdirectories are left untouched.")

    print(color_text("\nScanning directory...", "heading"))
    scan_result = scan_directory(directory)
    print(
        color_text(
            f"Scan complete. {scan_result['scanned']} file(s) found.",
            "success",
        )
    )
    if scan_result["skipped"]:
        print(
            color_text(
                f"Organizer script files skipped: {scan_result['skipped']}",
                "warning",
            )
        )

    if not scan_result["files"]:
        print(color_text("No files are available to organize.", "warning"))
        summary = organize_files(directory, scan_result, dry_run=True)
        display_summary(summary)
        return

    print("\n1. Dry run - preview category totals only")
    print("2. Organize files")
    print("3. Cancel")
    while True:
        choice = input("Select an option (1-3): ").strip()
        if choice in {"1", "2", "3"}:
            break
        print(color_text("Please enter 1, 2, or 3.", "warning"))

    if choice == "1":
        print(color_text("\nPreparing dry-run summary...", "heading"))
        summary = organize_files(directory, scan_result, dry_run=True)
    elif choice == "2":
        print(
            "\nFiles will be sorted into category folders in the selected "
            "directory. No files will be deleted."
        )
        confirmed = get_confirmation("Continue? (y/n): ")
        if not confirmed:
            print(color_text("Cancelled. No files were moved.", "warning"))
            return
        print(color_text("\nOrganizing files...", "heading"))
        summary = organize_files(directory, scan_result)
    else:
        print(color_text("Cancelled. No files were moved.", "warning"))
        return

    display_summary(summary)


if __name__ == "__main__":
    main()
