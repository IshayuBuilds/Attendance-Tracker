
# It tests the main functions with normal, boundary and invalid inputs
# and prints Pass or Fail for every test.

import builtins
import io
import os
from contextlib import redirect_stdout

import file_handler
from input_checks import get_date, get_subject, get_attendance_status, get_positive_number
from calculations import count_classes, get_percentage, classes_needed, classes_can_miss, find_at_risk
from reports import get_status_label, get_advice, make_report_lines

results = []   # every test result is stored here


def check(test_id, kind, description, test_input, expected, actual):
    """Compare the expected and actual output and store Pass or Fail."""
    if str(expected) == str(actual):
        result = "Pass"
    else:
        result = "Fail"
    results.append((test_id, kind, description, test_input, str(expected), str(actual), result))


def make_records(subject, present, absent, cancelled=0):
    """Make a list of fake attendance records for one subject."""
    records = []
    for i in range(present):
        records.append({"date": "2026-10-01", "subject": subject, "status": "P"})
    for i in range(absent):
        records.append({"date": "2026-10-02", "subject": subject, "status": "A"})
    for i in range(cancelled):
        records.append({"date": "2026-10-03", "subject": subject, "status": "C"})
    return records


def type_answers(answers):
    """Replace input() so that the test types the given answers for us."""
    answers = list(answers)

    def pretend_input(prompt=""):
        return answers.pop(0)

    builtins.input = pretend_input


def quiet(function, *arguments):
    """Run a function but hide what it prints (the error messages)."""
    hidden = io.StringIO()
    with redirect_stdout(hidden):
        answer = function(*arguments)
    return answer


def run_all_tests():
    results.clear()
    real_input = builtins.input

    # sample data (same numbers as our attendance.csv)
    all_records = (make_records("Calculus", 6, 2) + make_records("Electronics", 2, 5)
                   + make_records("English", 5, 1, 1) + make_records("Physics", 4, 4)
                   + make_records("Python", 7, 1))
    summary = count_classes(all_records)

    # ---------- normal test cases ----------
    check("T1", "Normal", "Count classes for Python (7 present, 1 absent)",
          "Python 7P 1A", "7 of 8",
          str(summary["Python"]["attended"]) + " of " + str(summary["Python"]["total"]))

    check("T2", "Normal", "Attendance percentage of Python",
          "attended=7, total=8", "87.5", round(get_percentage(7, 8), 1))

    check("T3", "Normal", "Classes needed to reach 75% (Electronics)",
          "attended=2, total=7", "13", classes_needed(2, 7))

    check("T4", "Normal", "Classes that can still be missed (Python)",
          "attended=7, total=8", "1", classes_can_miss(7, 8))

    check("T5", "Normal", "At-risk subjects, lowest first",
          "all 5 subjects", "['Electronics', 'Physics']",
          [item[0] for item in find_at_risk(summary)])

    check("T6", "Normal", "Advice rule for a very low subject",
          "need=13", "Very low: please speak to your faculty or mentor.", get_advice(13))

    # ---------- boundary / special test cases ----------
    check("T7", "Boundary", "Exactly 75% gives Warning and needs 0 classes",
          "attended=6, total=8",
          "75.0 Warning 0 0",
          str(round(get_percentage(6, 8), 1)) + " " + get_status_label(get_percentage(6, 8))
          + " " + str(classes_needed(6, 8)) + " " + str(classes_can_miss(6, 8)))

    check("T8", "Boundary", "Status labels at 74.9, 75, 79.9 and 80",
          "74.9, 75, 79.9, 80", "Critical Warning Warning Safe",
          get_status_label(74.9) + " " + get_status_label(75) + " "
          + get_status_label(79.9) + " " + get_status_label(80))

    check("T9", "Boundary", "Cancelled class is not counted (English 5P 1A 1C)",
          "English 5P 1A 1C", "5 of 6",
          str(summary["English"]["attended"]) + " of " + str(summary["English"]["total"]))

    check("T10", "Boundary", "Percentage when there are no classes (no divide by zero)",
          "attended=0, total=0", "0", get_percentage(0, 0))

    check("T11", "Boundary", "Report with no data",
          "empty list", "['No attendance data found.']", make_report_lines([]))

    # ---------- invalid input test cases ----------
    type_answers(["31-12-2026", "2026-13-01", "2026-10-16"])
    check("T12", "Invalid", "Wrong dates are rejected until a valid one is typed",
          "31-12-2026, 2026-13-01, 2026-10-16", "2026-10-16", quiet(get_date))

    type_answers(["x", "", "p"])
    check("T13", "Invalid", "Wrong status is rejected, 'p' is accepted as P",
          "x, (empty), p", "P", quiet(get_attendance_status))

    type_answers(["maths", "physics"])
    check("T14", "Invalid", "Unknown subject is rejected",
          "maths, physics", "Physics", quiet(get_subject, ["Calculus", "Physics"]))

    type_answers(["abc", "0", "-5", "3"])
    check("T15", "Invalid", "Words, zero and negative numbers are rejected",
          "abc, 0, -5, 3", "3", quiet(get_positive_number, "Number: "))

    builtins.input = real_input

    # ---------- file tests ----------
    original_file = file_handler.DATA_FILE

    file_handler.DATA_FILE = "no_such_file.csv"
    check("T16", "Invalid", "Missing CSV file does not crash the program",
          "no_such_file.csv", "[]", file_handler.load_records())

    file_handler.DATA_FILE = "test_data.csv"
    if os.path.exists("test_data.csv"):
        os.remove("test_data.csv")
    file_handler.save_record("2026-10-20", "Python", "P")
    check("T17", "Normal", "A saved record is read back from the CSV file",
          "save 2026-10-20 Python P",
          "[{'date': '2026-10-20', 'subject': 'Python', 'status': 'P'}]",
          file_handler.load_records())

    file = open("test_data.csv", "w")
    file.write("date,subject,status\n")
    file.write("2026-10-20,Python,P\n")
    file.write("2026-10-21,Python,Z\n")       # wrong status
    file.write(",Physics,A\n")                # empty date
    file.close()
    check("T18", "Invalid", "Broken lines in the CSV file are skipped",
          "1 good line, 2 broken lines", "1 record",
          str(len(quiet(file_handler.load_records))) + " record")

    if os.path.exists("test_data.csv"):
        os.remove("test_data.csv")
    file_handler.DATA_FILE = original_file

    return results


if __name__ == "__main__":
    all_results = run_all_tests()
    passed = 0

    for r in all_results:
        print(r[0].ljust(4) + r[6].ljust(6) + "[" + r[1] + "] " + r[2])
        if r[6] == "Pass":
            passed = passed + 1
        else:
            print("      expected: " + r[4])
            print("      actual  : " + r[5])

    print()
    print(str(passed) + " of " + str(len(all_results)) + " tests passed.")
