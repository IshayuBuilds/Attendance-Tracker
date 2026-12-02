# calculations.py

TARGET = 75   # a student needs at least 75% attendance


def count_classes(records):
    """Count attended classes and total classes for every subject.
    Returns a dictionary like:
    {"Physics": {"attended": 4, "total": 8}, "Python": {"attended": 7, "total": 8}}
    Cancelled classes (status C) are not counted.
    """
    summary = {}

    for row in records:
        subject = row["subject"]
        status = row["status"]

        if status == "C":      # cancelled class, so skip it
            continue

        if subject not in summary:
            summary[subject] = {"attended": 0, "total": 0}

        summary[subject]["total"] = summary[subject]["total"] + 1
        if status == "P":
            summary[subject]["attended"] = summary[subject]["attended"] + 1

    return summary


def get_percentage(attended, total):
    """Attendance percentage = attended * 100 / total."""
    if total == 0:
        return 0
    return attended * 100 / total


def classes_needed(attended, total):
    """How many classes must be attended in a row to reach TARGET percent?
    We add one attended class at a time until the target is reached.
    (We multiply by 100 instead of dividing, so there are no decimal errors.)
    """
    extra = 0
    while (attended + extra) * 100 < TARGET * (total + extra):
        extra = extra + 1
    return extra


def classes_can_miss(attended, total):
    """How many more classes can be missed and still stay at TARGET percent or above?
    We add one missed class at a time and stop when the percentage would go below TARGET.
    """
    miss = 0
    while attended * 100 >= TARGET * (total + miss + 1):
        miss = miss + 1
    return miss


def get_second(item):
    """Helper for sorting: returns the second value of a pair."""
    return item[1]


def find_at_risk(summary):
    """Return a list of (subject, percentage) pairs for subjects below TARGET.
    The subject with the lowest percentage comes first.
    """
    at_risk = []

    for subject in summary:
        attended = summary[subject]["attended"]
        total = summary[subject]["total"]
        percentage = get_percentage(attended, total)
        if percentage < TARGET:
            at_risk.append((subject, percentage))

    at_risk.sort(key=get_second)   # sort by percentage, lowest first
    return at_risk
