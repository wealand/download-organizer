import os
import shutil
import argparse
import logging
import re
from collections import defaultdict
from datetime import datetime

# --- Configuration ---
# Define the base directory for downloads.
# IMPORTANT: Change this path to your actual Downloads folder.
DEFAULT_DOWNLOADS_DIR = os.path.expanduser("~/Downloads")

# Define categories and their associated file extensions.
# Files will be moved into folders named after the category key (e.g., "Images").
CATEGORIES = {
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff", ".webp"],
    "Documents": [".pdf", ".doc", ".docx", ".txt", ".rtf", ".odt", ".pages", ".md"],
    "Spreadsheets": [".xls", ".xlsx", ".csv", ".numbers"],
    "Presentations": [".ppt", ".pptx", ".key"],
    "Videos": [".mp4", ".mov", ".avi", ".mkv", ".flv", ".wmv"],
    "Audio": [".mp3", ".wav", ".aac", ".flac", ".ogg"],
    "Archives": [".zip", ".rar", ".7z", ".tar", ".gz", ".bz2"],
    "Software": [".exe", ".dmg", ".pkg", ".app", ".deb", ".rpm"],
    "Code": [".py", ".js", ".html", ".css", ".json", ".xml", ".sh", ".java", ".c", ".cpp", ".h"],
    "Torrents": [".torrent"],
}

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

def is_invoice_or_receipt(filename):
    """
    Detects if a file is likely an invoice, receipt, or hotel bill based on filename patterns.
    Returns True if the file matches common invoice/receipt patterns.
    """
    filename_lower = filename.lower()

    # Common invoice/receipt keywords
    invoice_keywords = [
        'invoice', 'receipt', 'bill', 'statement', 'payment',
        'expense', 'hotel', 'booking', 'reservation', 'folio',
        'confirmation', 'order', 'purchase'
    ]

    # Common hotel chains and travel sites
    hotel_brands = [
        'marriott', 'hilton', 'hyatt', 'ihg', 'holiday inn',
        'sheraton', 'westin', 'intercontinental', 'doubletree',
        'hampton', 'courtyard', 'residence inn', 'fairfield',
        'radisson', 'best western', 'days inn', 'comfort',
        'la quinta', 'motel', 'airbnb', 'vrbo', 'expedia',
        'booking.com', 'hotels.com', 'priceline', 'kayak',
        'united', 'delta', 'american', 'southwest', 'jetblue',
        'alaska', 'spirit', 'frontier'
    ]

    # Cell phone carriers
    carriers = [
        't-mobile', 'tmobile', 'verizon', 'at&t', 'att',
        'sprint', 'mint mobile', 'cricket', 'boost',
        'metro pcs', 'metropcs', 'visible', 'xfinity mobile',
        'google fi', 'us cellular', 'straight talk'
    ]

    # Check for invoice/receipt keywords
    for keyword in invoice_keywords:
        if keyword in filename_lower:
            return True

    # Check for hotel brands
    for brand in hotel_brands:
        if brand.replace(' ', '') in filename_lower or brand in filename_lower:
            return True

    # Check for cell phone carriers
    for carrier in carriers:
        if carrier.replace(' ', '') in filename_lower or carrier in filename_lower:
            return True

    # Check for common invoice number patterns (e.g., INV-12345, #12345)
    if re.search(r'(inv|rcpt|bill)[-_]?\d+', filename_lower):
        return True

    # Check for date patterns common in receipts (e.g., 2026-04-14, 04142026)
    if re.search(r'\d{4}[-_]?\d{2}[-_]?\d{2}', filename_lower):
        # Only consider it a receipt if it also has some context
        if any(word in filename_lower for word in ['summary', 'statement', 'sonic', 'trip', 'flight']):
            return True

    return False

def get_file_category(extension):
    """
    Determines the category of a file based on its extension.
    Returns the category name (e.g., "Images") or "Other" if not found.
    """
    for category, extensions in CATEGORIES.items():
        if extension.lower() in extensions:
            return category
    return "Other"

def organize_downloads(source_dir, dry_run=False):
    """
    Organizes files in the source_dir into subfolders based on CATEGORIES.
    If dry_run is True, it only prints actions without modifying files.
    """
    logger.info(f"Starting download organization in: {source_dir}")
    if dry_run:
        logger.info("--- DRY RUN MODE --- No files will be moved or created.")

    # Create a reverse lookup for extensions for quick access
    extension_to_category = {}
    for category, extensions in CATEGORIES.items():
        for ext in extensions:
            extension_to_category[ext] = category

    # Ensure the source directory exists
    if not os.path.isdir(source_dir):
        logger.error(f"Source directory not found: {source_dir}")
        return

    # List all entries in the source directory
    entries = os.listdir(source_dir)
    files_to_move = []

    for entry in entries:
        full_path = os.path.join(source_dir, entry)

        # Skip directories and the script itself (if placed in Downloads)
        if os.path.isdir(full_path) or entry == os.path.basename(__file__):
            continue

        # Get file extension
        _, extension = os.path.splitext(entry)
        category_name = get_file_category(extension)

        # Check if this is an invoice/receipt and should go to special subfolder
        subfolder = None
        if category_name == "Documents" and is_invoice_or_receipt(entry):
            subfolder = "Invoices_and_Receipts"
            destination_folder = os.path.join(source_dir, category_name, subfolder)
        else:
            # Determine destination folder
            destination_folder = os.path.join(source_dir, category_name)

        files_to_move.append({
            "source_path": full_path,
            "destination_folder": destination_folder,
            "filename": entry,
            "category": category_name,
            "subfolder": subfolder
        })

    if not files_to_move:
        logger.info("No files to organize.")
        return

    for item in files_to_move:
        source_path = item["source_path"]
        destination_folder = item["destination_folder"]
        filename = item["filename"]
        category = item["category"]
        subfolder = item.get("subfolder")

        # Ensure destination folder exists
        if not dry_run and not os.path.exists(destination_folder):
            logger.info(f"Creating directory: {destination_folder}")
            os.makedirs(destination_folder)

        # Handle potential filename conflicts
        base_name, ext = os.path.splitext(filename)
        dest_path = os.path.join(destination_folder, filename)
        counter = 1
        while not dry_run and os.path.exists(dest_path):
            new_filename = f"{base_name}-{counter}{ext}"
            dest_path = os.path.join(destination_folder, new_filename)
            counter += 1

        # Build action message
        if subfolder:
            action = f"Move '{filename}' to '{category}/{subfolder}/'"
        else:
            action = f"Move '{filename}' to '{category}/'"

        if counter > 1:
            action += f" (renamed to '{os.path.basename(dest_path)}' due to conflict)"

        if dry_run:
            logger.info(f"[DRY RUN] {action}")
        else:
            try:
                shutil.move(source_path, dest_path)
                logger.info(action)
            except Exception as e:
                logger.error(f"Failed to move '{filename}': {e}")

    logger.info("Download organization complete.")


def main():
    parser = argparse.ArgumentParser(
        description="Organize your downloads folder by file type.",
        formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument(
        "--path",
        default=DEFAULT_DOWNLOADS_DIR,
        help=f"The path to the downloads folder to organize. (Default: {DEFAULT_DOWNLOADS_DIR})"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Perform a dry run: print actions without actually moving files."
    )
    
    args = parser.parse_args()
    
    organize_downloads(args.path, args.dry_run)

if __name__ == "__main__":
    main()
