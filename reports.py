# This file decides the status (Safe / Warning / Critical),
# prints the report, the at-risk list, the bar chart and the what-if result.

from datetime import date
from calculations import TARGET, count_classes, get_percentage
from calculations import classes_needed, classes_can_miss, find_at_risk


def get_status_label(percentage):
    """Critical = below 75, Warning = 75 to 79.9, Safe = 80 or more."""
    if percentage < TARGET:
        return "Critical"
    elif percentage < TARGET + 5:
        return "Warning"
    else:
        return "Safe"


def get_advice(need):
    """Simple rules that turn the number of classes needed into advice."""
    if need == 0:
        return "You are fine. Keep it up."
    elif need <= 5:
        return "Attend the next " + str(need) + " classes without a break."
    elif need <= 10:
        return "Serious: try not to miss any class from now on."
    else:
        return "Very low: please speak to your faculty or mentor."


def make_report_lines(records):
    """Build the report as a list of text lines (used for printing and for saving)."""
    summary = count_classes(records)
    lines = []

    if len(summary) == 0:
        lines.append("No attendance data found.")
        return lines

    lines.append("Subject".ljust(14) + "Att/Total".ljust(11) + "%".ljust(8)
                 + "Status".ljust(10) + "Need".ljust(6) + "CanMiss")
    lines.append("-" * 56)

    all_attended = 0
    all_total = 0

    for subject in sorted(summary):
        attended = summary[subject]["attended"]
        total = summary[subject]["total"]

        percentage = get_percentage(attended, total)
        status = get_status_label(percentage)
        need = classes_needed(attended, total)
        can_miss = classes_can_miss(attended, total)

        lines.append(subject.ljust(14)
                     + (str(attended) + "/" + str(total)).ljust(11)
                     + str(round(percentage, 1)).ljust(8)
                     + status.ljust(10)
                     + str(need).ljust(6)
                     + str(can_miss))

        all_attended = all_attended + attended
        all_total = all_total + total

    overall = get_percentage(all_attended, all_total)
    lines.append("-" * 56)
    lines.append("Overall attendance: " + str(round(overall, 1)) + "%  (" + get_status_label(overall) + ")")
    lines.append("Need = classes to attend in a row to reach " + str(TARGET) + "%")
    lines.append("CanMiss = classes you can still skip")
    return lines


def show_report(records):
    """Print the report on the screen."""
    print()
    for line in make_report_lines(records):
        print(line)
    print()


def save_report(records):
    """Save the report in report.txt."""
    lines = make_report_lines(records)
    try:
        file = open("report.txt", "w")
        file.write("ATTENDANCE REPORT  (" + str(date.today()) + ")\n\n")
        for line in lines:
            file.write(line + "\n")
        file.close()
        print("Report saved in report.txt")
    except OSError:
        print("Sorry, the report could not be saved.")


def show_what_if(records, subject, missed):
    """Show what happens to the percentage if the student misses 'missed' more classes."""
    summary = count_classes(records)

    if subject not in summary:
        print("No counted classes for this subject yet.")
        return

    attended = summary[subject]["attended"]
    total = summary[subject]["total"]

    now = get_percentage(attended, total)
    after = get_percentage(attended, total + missed)

    print(subject + ": " + str(round(now, 1)) + "% now, "
          + str(round(after, 1)) + "% if you miss " + str(missed)
          + " more class(es) (" + get_status_label(after) + ")")


def show_at_risk(records):
    """Show the subjects below the target with simple advice."""
    summary = count_classes(records)

    if len(summary) == 0:
        print("No attendance data found.")
        return

    at_risk = find_at_risk(summary)

    if len(at_risk) == 0:
        print("Good news! No subject is below " + str(TARGET) + "%.")
        return

    print()
    print("Subjects below " + str(TARGET) + "% (lowest first):")
    for item in at_risk:
        subject = item[0]
        percentage = item[1]
        need = classes_needed(summary[subject]["attended"], summary[subject]["total"])
        print("- " + subject + ": " + str(round(percentage, 1)) + "%")
        print("    " + get_advice(need))
    print()


def show_bar_chart(records):
    """Draw a simple bar chart with # signs (each # = 5%)."""
    summary = count_classes(records)

    if len(summary) == 0:
        print("No attendance data found.")
        return

    target_position = TARGET // 5   # the target line is drawn after this many #

    print()
    print("Attendance chart (each # = 5%, | = " + str(TARGET) + "% target)")
    for subject in sorted(summary):
        percentage = get_percentage(summary[subject]["attended"], summary[subject]["total"])
        bar = "#" * int(percentage // 5)
        bar = bar.ljust(20)
        # put the target mark | inside the bar area
        bar = bar[:target_position] + "|" + bar[target_position:]
        print(subject.ljust(13) + bar + " " + str(round(percentage, 1)) + "%")
    print()


def save_chart_image(records):
    """Save a proper bar chart picture (attendance_chart.png) using Matplotlib."""
    summary = count_classes(records)

    if len(summary) == 0:
        print("No attendance data found.")
        return

    try:
        import matplotlib
        matplotlib.use("Agg")   # draw into a file, no window needed
        import matplotlib.pyplot as plt
    except ImportError:
        print("Matplotlib is not installed, so the picture cannot be made.")
        print("(Install it with:  pip install matplotlib)")
        return

    names = []
    values = []
    colors = []

    for subject in sorted(summary):
        percentage = get_percentage(summary[subject]["attended"], summary[subject]["total"])
        label = get_status_label(percentage)

        names.append(subject)
        values.append(percentage)
        if label == "Safe":
            colors.append("green")
        elif label == "Warning":
            colors.append("orange")
        else:
            colors.append("red")

    plt.figure(figsize=(8, 5))
    plt.bar(names, values, color=colors)
    plt.axhline(TARGET, color="black", linestyle="--", label="Target " + str(TARGET) + "%")

    for i in range(len(names)):
        plt.text(i, values[i] + 1, str(round(values[i], 1)) + "%", ha="center")

    plt.title("Subject-wise Attendance")
    plt.ylabel("Attendance (%)")
    plt.ylim(0, 100)
    plt.legend()
    plt.savefig("attendance_chart.png")
    plt.close()
    print("Chart saved as attendance_chart.png")
