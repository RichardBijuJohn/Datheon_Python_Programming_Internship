# Automated File Organizer

## Project structure

```text
Automated-File-Organizer/
├── organizer.py
└── README.md
```

`organizer.py` asks you to choose one directory, scans only files directly in it, shows a preview, and lets you run a dry run or confirm moving files into category folders. It never deletes files, scans subdirectories, or overwrites an existing destination file. Name conflicts receive suffixes such as `_1` and `_2`.

## Implementation plan

1. Map file extensions to the requested categories.
2. Validate the selected directory and scan its immediate files with `os.scandir()`.
3. Show the planned destinations and require the user to choose dry run, organize, or cancel.
4. Create only the needed category folders, move files safely, and report counts.

## Run in VS Code

1. Open the `Automated-File-Organizer` folder in VS Code.
2. Choose **Terminal > New Terminal**.
3. Run `python organizer.py` (or `py organizer.py` on Windows).
4. Enter the path of a directory you specifically want to organize.
5. Review the planned moves. Choose **1** to preview without changes, **2** to organize and then confirm, or **3** to cancel.

## Test safely with a separate folder

Create a temporary folder, for example `C:\Users\YourName\Desktop\Organizer-Test`, and add a few copies of files with different extensions, such as a `.txt`, `.jpg`, `.pdf`, `.zip`, and an unfamiliar extension. Keep important files out of this test folder.

Run the program and enter that test folder's path. First choose **1** to check the planned categories; a dry run does not create folders or move anything. Run the program again, choose **2**, and confirm with `y` to test actual moves. To test collision handling, place another file with the same name in one of the resulting category folders before organizing a second file of that name; the incoming file should receive a numbered suffix.

The summary distinguishes scanned, moved, skipped, and errored files, counts folders created, and shows per-category totals. No external packages are required.
