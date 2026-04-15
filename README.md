# Download Folder Organizer

This Python script helps you keep your downloads folder tidy by automatically organizing files into subfolders based on their file types.

## Features

*   **Automatic Categorization:** Files are moved into predefined category folders (e.g., `Images`, `Documents`, `Videos`, `Archives`).
*   **Smart Invoice/Receipt Detection:** Automatically detects and organizes invoices, receipts, hotel bills, flight confirmations, and cell phone bills into a dedicated `Documents/Invoices_and_Receipts/` subfolder. Recognizes:
    *   Common keywords (invoice, receipt, bill, statement, payment, booking, etc.)
    *   Hotel chains (Marriott, Hilton, Hyatt, Airbnb, etc.)
    *   Airlines (United, Delta, American, Southwest, etc.)
    *   Cell phone carriers (T-Mobile, Verizon, AT&T, Sprint, etc.)
    *   Invoice number patterns and common naming conventions
*   **Customizable Categories:** Easily modify the script to add, remove, or change file type categories.
*   **Dry Run Mode:** Preview the organization changes before they are applied, ensuring you're happy with the proposed moves.
*   **Conflict Resolution:** Handles files with the same name by appending a counter (e.g., `report.pdf` and `report-1.pdf`).
*   **"Other" Category:** Files with unrecognized extensions are moved into an "Other" folder.

## Setup

1.  **Save the Script:**
    Save the `organize_downloads.py` script (provided separately) into a convenient location on your computer, for example, in a new folder like `~/Scripts/download_organizer/`.

2.  **Verify Python:**
    Ensure you have Python 3 installed. You can check by running:
    ```bash
    python3 --version
    ```
    If not installed, please download it from [python.org](https://www.python.org/).

3.  **Configure Downloads Path (Optional but Recommended):**
    By default, the script targets `~/Downloads`. If your downloads folder is located elsewhere, you can either:
    *   Edit the `DEFAULT_DOWNLOADS_DIR` variable directly in the `organize_downloads.py` script.
    *   Specify the path using the `--path` argument when running the script (e.g., `python3 organize_downloads.py --path /path/to/my/downloads`).

## How to Run

Navigate to the directory where you saved the script in your terminal.

1.  **Perform a Dry Run (Highly Recommended First):**
    To see exactly what the script will do without actually moving any files, run:
    ```bash
    python3 organize_downloads.py --dry-run
    ```
    Review the output to ensure the proposed organization is what you expect.

2.  **Execute the Script:**
    Once you're satisfied with the dry run output, run the script to move the files:
    ```bash
    python3 organize_downloads.py
    ```

## Scheduling for Automatic Organization

### macOS (Recommended: launchd)

For macOS, `launchd` is the recommended way to schedule tasks. A wrapper script (`run_organizer.sh`) is included that tracks when the script last ran and only executes if a week has passed.

1.  **Grant Full Disk Access:**
    *   Open **System Settings → Privacy & Security → Full Disk Access**
    *   Click the lock icon and authenticate
    *   Click the **+** button and add `/usr/bin/python3`
    *   Toggle the switch to enable it

2.  **Install the launchd job:**
    The repository includes a sample plist file. Edit it to match your paths and install:
    ```bash
    cp com.user.download-organizer.plist ~/Library/LaunchAgents/
    launchctl load ~/Library/LaunchAgents/com.user.download-organizer.plist
    ```

The job will run:
- Every Sunday at midnight
- At system startup (if a week has passed since last run)
- Automatically catch up on missed runs

### Linux (cron)

To run the script automatically every week using `cron`:

1.  **Open Crontab:**
    ```bash
    crontab -e
    ```

2.  **Add the Cron Job:**
    ```cron
    0 0 * * 0 /usr/bin/env python3 /path/to/your/script/organize_downloads.py
    ```

3.  **Save and Exit:**
    *   If using `nano`: Press `Ctrl+X`, then `Y`, then `Enter`.
    *   If using `vim`: Press `Esc`, then type `:wq` and press `Enter`.

## How to Stop/Uninstall

1.  **Remove the Script:**
    Delete the `organize_downloads.py` file and the `download_organizer` folder from your system.

2.  **Remove the Scheduled Job:**
    
    **For macOS (launchd):**
    ```bash
    launchctl unload ~/Library/LaunchAgents/com.user.download-organizer.plist
    rm ~/Library/LaunchAgents/com.user.download-organizer.plist
    ```
    
    **For Linux (cron):**
    *   Open your crontab editor: `crontab -e`
    *   Find and delete the line you added for the `organize_downloads.py` script.
    *   Save and exit the crontab editor.

## Important Notes

*   **Backup Your Data:** While the script is designed to be safe, it's always good practice to back up your important files before running any new automation script on your system, especially one that moves files.
*   **Review Dry Run Output:** Always perform a dry run first to understand the script's actions.
*   **Customize Categories:** Feel free to edit the `CATEGORIES` dictionary in the script to better suit your organizational preferences.
