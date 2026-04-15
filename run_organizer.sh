#!/bin/bash
# Wrapper script for download organizer with weekly run tracking

SCRIPT_DIR="/Users/awealand/GeminiCLI/download_organizer"
LAST_RUN_FILE="$SCRIPT_DIR/.last_run"
CURRENT_TIME=$(date +%s)
ONE_WEEK=604800  # seconds in one week

# Check if last run file exists and read it
if [ -f "$LAST_RUN_FILE" ]; then
    LAST_RUN=$(cat "$LAST_RUN_FILE")
    TIME_DIFF=$((CURRENT_TIME - LAST_RUN))

    # If less than a week has passed, exit
    if [ $TIME_DIFF -lt $ONE_WEEK ]; then
        echo "$(date): Skipping - last run was $(($TIME_DIFF / 86400)) days ago" >> "$SCRIPT_DIR/organizer.log"
        exit 0
    fi
fi

# Run the organizer
echo "$(date): Running download organizer" >> "$SCRIPT_DIR/organizer.log"
/usr/bin/env python3 "$SCRIPT_DIR/organize_downloads.py" >> "$SCRIPT_DIR/organizer.log" 2>&1

# Update last run time
echo "$CURRENT_TIME" > "$LAST_RUN_FILE"
