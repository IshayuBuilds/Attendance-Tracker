# input_checks.py

from datetime import datetime

VALID_STATUS = ["P", "A", "C"]   # P = present, A = absent, C = cancelled


def get_date():
    """Ask for a date in YYYY-MM-DD format."""
    while True:
        text = input("Date (YYYY-MM-DD): ").strip()
        try:
            datetime.strptime(text, "%Y-%m-%d")   # this fails if the date is wrong
            return text
        except ValueError:
            print("Invalid date. Please use the format YYYY-MM-DD.")


def get_subject(subject_list):
    """Ask for a subject that is already in the list."""
    while True:
        print("Subjects:", ", ".join(subject_list))
        text = input("Subject: ").strip().title()
        if text in subject_list:
            return text
        print("Subject not found. Please type one from the list.")


def get_yes_no(message):
    """Ask a yes/no question. Returns True for y and False for n."""
    while True:
        text = input(message).strip().lower()
        if text == "y" or text == "yes":
            return True
        if text == "n" or text == "no":
            return False
        print("Please type y or n.")


def get_subject_or_new(subject_list):
    """Ask for a subject. A new subject is allowed, but only after the user confirms."""
    while True:
        if len(subject_list) > 0:
            print("Subjects:", ", ".join(subject_list))
        else:
            print("No subjects yet.")

        text = input("Subject (type a new name to add a subject): ").strip().title()

        if text == "":
            print("Subject cannot be empty.")
        elif text in subject_list:
            return text
        elif get_yes_no(text + " is a new subject. Add it? (y/n): "):
            return text


def get_attendance_status():
    """Ask for P, A or C."""
    while True:
        text = input("Status (P = present, A = absent, C = cancelled): ").strip().upper()
        if text in VALID_STATUS:
            return text
        print("Invalid status. Please type P, A or C.")


def get_positive_number(message):
    """Ask for a whole number greater than 0."""
    while True:
        text = input(message).strip()
        if text.isdigit() and int(text) > 0:
            return int(text)
        print("Please enter a whole number greater than 0.")
