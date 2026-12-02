# file_handler.py

import csv
import os

DATA_FILE = "attendance.csv"
VALID_STATUS = ["P", "A", "C"]   # P = present, A = absent, C = cancelled


def load_records():
    """Read attendance.csv and return a list of records.
    Every record is a dictionary like:
    {"date": "2026-09-21", "subject": "Calculus", "status": "P"}
    - If the file does not exist yet, we return an empty list.
    - Broken lines (empty date, wrong status, ...) are skipped.
    """
    records = []
    skipped = 0

    if not os.path.exists(DATA_FILE):
        return records

    try:
        file = open(DATA_FILE, "r")
        reader = csv.DictReader(file)
        for row in reader:
            # "or ''" makes sure a missing value becomes an empty text
            date = (row.get("date") or "").strip()
            subject = (row.get("subject") or "").strip().title()
            status = (row.get("status") or "").strip().upper()

            if date != "" and subject != "" and status in VALID_STATUS:
                records.append({"date": date, "subject": subject, "status": status})
            else:
                skipped = skipped + 1
        file.close()
    except (OSError, csv.Error):
        print("Sorry, the file " + DATA_FILE + " could not be read.")

    if skipped > 0:
        print("Note: " + str(skipped) + " broken line(s) in " + DATA_FILE + " were skipped.")

    return records


def save_record(date, subject, status):
    """Add one new line at the end of attendance.csv.
    Returns True if saved, False if something went wrong.
    """
    file_exists = os.path.exists(DATA_FILE)

    try:
        file = open(DATA_FILE, "a", newline="")
        writer = csv.writer(file)

        # if the file is new, write the heading line first
        if not file_exists:
            writer.writerow(["date", "subject", "status"])

        writer.writerow([date, subject, status])
        file.close()
        return True
    except OSError:
        print("Sorry, the record could not be saved. Is the file open in another program?")
        return False
