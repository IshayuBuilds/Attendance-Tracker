# main.py

from file_handler import load_records, save_record
from input_checks import get_date, get_subject, get_subject_or_new
from input_checks import get_attendance_status, get_positive_number, get_yes_no
from reports import show_report, save_report, show_what_if
from reports import show_at_risk, show_bar_chart, save_chart_image


def get_subject_list(records):
    """Make a sorted list of all subject names found in the records."""
    subjects = []
    for row in records:
        if row["subject"] not in subjects:
            subjects.append(row["subject"])
    subjects.sort()
    return subjects


def add_record(records):
    """Option 2: take a new attendance record from the user and save it."""
    subjects = get_subject_list(records)

    date = get_date()
    subject = get_subject_or_new(subjects)
    status = get_attendance_status()

    # conflict check: is there already a record for this subject on this date?
    for row in records:
        if row["date"] == date and row["subject"] == subject:
            print("A record for " + subject + " on " + date + " already exists.")
            if get_yes_no("Add it again anyway? (y/n): ") == False:
                print("Record not added.")
                return
            break

    saved = save_record(date, subject, status)
    if saved:
        records.append({"date": date, "subject": subject, "status": status})
        print("Record saved.")


def what_if(records):
    """Option 3: ask a subject and a number, then show the new percentage."""
    subjects = get_subject_list(records)
    if len(subjects) == 0:
        print("No data available.")
        return

    subject = get_subject(subjects)
    missed = get_positive_number("How many upcoming classes might you miss? ")
    show_what_if(records, subject, missed)


def chart_menu(records):
    """Option 5: show the text chart, then offer to save a picture."""
    show_bar_chart(records)
    if len(records) > 0:
        if get_yes_no("Save this chart as a picture? (y/n): "):
            save_chart_image(records)


def main():
    records = load_records()

    while True:
        print("=== Attendance Tracker ===")
        print("1. View attendance report")
        print("2. Add attendance record")
        print("3. What-if: miss upcoming classes")
        print("4. Show at-risk subjects")
        print("5. Show attendance bar chart")
        print("6. Save report to a text file")
        print("7. Exit")
        choice = input("Choose an option (1-7): ").strip()

        if choice == "1":
            show_report(records)
        elif choice == "2":
            add_record(records)
        elif choice == "3":
            what_if(records)
        elif choice == "4":
            show_at_risk(records)
        elif choice == "5":
            chart_menu(records)
        elif choice == "6":
            save_report(records)
        elif choice == "7":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please enter a number from 1 to 7.")


if __name__ == "__main__":
    main()
