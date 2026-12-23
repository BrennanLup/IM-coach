#!/usr/bin/env python3
"""Training baseline from a Garmin Connect activities export (Activities.csv).

For athletes who don't connect athletedata. In Garmin Connect: Activities, All
Activities, then Export CSV (scroll first to load the last 3 months).

  python baseline_csv.py Activities.csv --weeks 12 [--today 2027-01-03] [--json]

Prints weekly hours per sport (swim, bike, run, strength, walk/hike, other), the
longest session per sport, sessions per week, highest max HR, and the average of
the last 4 complete weeks, which is the usual starting point for week 1 of a plan.
Distances are reported in whatever unit the export used (km or mi; swims in m or yd).
"""
import argparse
import csv
import datetime as dt
import json
import sys
from collections import defaultdict

SPORT_WORDS = [
    ("swim", ("swim", "pool", "open water")),
    ("bike", ("cycl", "bike", "biking", "ride", "virtual ride", "indoor cycling", "spin")),
    ("run", ("run", "treadmill", "track")),
    ("strength", ("strength", "weight", "hiit", "yoga", "pilates", "mobility")),
    ("walk", ("walk", "hik")),
]
TRAINING = ("swim", "bike", "run")


def sport_of(activity_type):
    t = (activity_type or "").lower()
    for sport, words in SPORT_WORDS:
        if any(w in t for w in words):
            return sport
    return "other"


def parse_duration(text):
    """'01:02:03', '1:02:03.4', '62:03' or seconds -> hours (float)."""
    text = (text or "").strip()
    if not text or text == "--":
        return 0.0
    parts = text.split(":")
    try:
        nums = [float(p) for p in parts]
    except ValueError:
        return 0.0
    while len(nums) < 3:
        nums.insert(0, 0.0)
    h, m, s = nums[-3:]
    return h + m / 60 + s / 3600


def parse_number(text):
    text = (text or "").replace(",", "").strip()
    try:
        return float(text)
    except ValueError:
        return None


def parse_date(text):
    text = (text or "").strip()
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d", "%m/%d/%Y %H:%M", "%m/%d/%Y", "%d/%m/%Y %H:%M"):
        try:
            return dt.datetime.strptime(text, fmt).date()
        except ValueError:
            continue
    return None


def pick(row, *names):
    for n in names:
        for k in row:
            if k and k.strip().lower() == n.lower():
                return row[k]
    return None


def baseline(path, weeks=12, today=None):
    today = today or dt.date.today()
    this_monday = today - dt.timedelta(days=today.weekday())
    first_monday = this_monday - dt.timedelta(weeks=weeks)
    by_week = defaultdict(lambda: defaultdict(float))
    sessions = defaultdict(int)
    longest = {}
    max_hr = None
    skipped = 0
    with open(path, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            d = parse_date(pick(row, "Date", "Start Time", "Activity Date"))
            if not d:
                skipped += 1
                continue
            if d < first_monday or d > today:
                continue
            sport = sport_of(pick(row, "Activity Type", "Type", "Sport"))
            hours = parse_duration(pick(row, "Time", "Elapsed Time", "Moving Time", "Duration"))
            dist = parse_number(pick(row, "Distance"))
            hr = parse_number(pick(row, "Max HR", "Max Heart Rate"))
            wk = (d - dt.timedelta(days=d.weekday())).isoformat()
            by_week[wk][sport] += hours
            sessions[wk] += 1
            if hr and (max_hr is None or hr > max_hr):
                max_hr = hr
            if sport not in longest or hours > longest[sport]["hours"]:
                longest[sport] = {"date": d.isoformat(), "hours": round(hours, 2), "distance": dist,
                                  "title": pick(row, "Title", "Activity Name") or ""}
    week_rows = []
    for i in range(weeks + 1):
        wk = (first_monday + dt.timedelta(weeks=i)).isoformat()
        s = by_week.get(wk, {})
        training = sum(v for k, v in s.items() if k in TRAINING)
        week_rows.append({"week": wk, "partial": wk == this_monday.isoformat(),
                          "training_hours": round(training, 1),
                          "by_sport_hours": {k: round(v, 1) for k, v in sorted(s.items())},
                          "sessions": sessions.get(wk, 0)})
    complete = [w for w in week_rows if not w["partial"]]
    last4 = complete[-4:]
    avg4 = round(sum(w["training_hours"] for w in last4) / max(len(last4), 1), 1)
    best = max(complete, key=lambda w: w["training_hours"], default=None)
    return {"from": first_monday.isoformat(), "to": today.isoformat(), "weeks": week_rows,
            "avg_training_hours_last_4_complete_weeks": avg4,
            "suggested_week1_hours": round(avg4 * 2) / 2,
            "best_week": best, "longest": longest, "max_hr_observed": max_hr, "rows_skipped": skipped}


def to_markdown(b):
    sports = sorted({s for w in b["weeks"] for s in w["by_sport_hours"]})
    lines = [f"Baseline {b['from']} to {b['to']} (training = swim + bike + run; walks and strength shown separately)", "",
             "| Week | Training h | " + " | ".join(sports) + " | Sessions |",
             "| " + " | ".join(["---"] * (3 + len(sports))) + " |"]
    for w in b["weeks"]:
        label = w["week"] + (" (in progress)" if w["partial"] else "")
        cells = [label, f"{w['training_hours']:g}"] + [f"{w['by_sport_hours'].get(s, 0):g}" for s in sports] + [str(w["sessions"])]
        lines.append("| " + " | ".join(cells) + " |")
    lines += ["", f"Average of last 4 complete weeks: {b['avg_training_hours_last_4_complete_weeks']} h (suggested week 1: {b['suggested_week1_hours']:g} h)"]
    if b["best_week"]:
        lines.append(f"Biggest week: {b['best_week']['week']} with {b['best_week']['training_hours']} h")
    for s, l in sorted(b["longest"].items()):
        lines.append(f"Longest {s}: {l['hours']} h on {l['date']}" + (f", distance {l['distance']:g}" if l["distance"] else ""))
    if b["max_hr_observed"]:
        lines.append(f"Highest max HR: {b['max_hr_observed']:g} bpm")
    if b["rows_skipped"]:
        lines.append(f"Skipped {b['rows_skipped']} rows with no readable date.")
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv")
    ap.add_argument("--weeks", type=int, default=12)
    ap.add_argument("--today", help="YYYY-MM-DD, default today")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    b = baseline(a.csv, a.weeks, dt.date.fromisoformat(a.today) if a.today else None)
    sys.stdout.write(json.dumps(b, indent=2) + "\n" if a.json else to_markdown(b))
    return b


if __name__ == "__main__":
    main()
