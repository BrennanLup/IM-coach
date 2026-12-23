#!/usr/bin/env python3
"""Week-by-week training plan backbone: phases, weekly hours, recovery weeks and taper.

Example:
  python periodize.py --start 2027-01-04 --race 2027-04-04 --race-type 70.3 \
      --start-hours 10 --peak-hours 20 --peak-weeks 3

Weeks run Monday to Sunday. The last week is race week. Loading weeks ramp from
--start-hours toward --peak-hours (never more than --max-ramp per loading week), the
last --peak-weeks loading weeks sit at the peak, every --recovery-every-th week is a
recovery week, and the taper (default by race type) closes the plan.

Race types and default sport split (share of weekly hours):
  sprint, olympic      swim 0.22 bike 0.45 run 0.33  taper 1 week
  70.3                 swim 0.18 bike 0.52 run 0.30  taper 2 weeks
  ironman              swim 0.15 bike 0.55 run 0.30  taper 3 weeks
  5k, 10k              run 1.0                        taper 1 week
  half, marathon       run 1.0                        taper 2 weeks
  gran-fondo, tt       bike 1.0                       taper 1 week
Override the split with --split "swim=0.2,bike=0.5,run=0.3".
"""
import argparse
import datetime as dt
import json
import math
import sys

RACE_DEFAULTS = {
    "sprint": ({"swim": 0.22, "bike": 0.45, "run": 0.33}, 1),
    "olympic": ({"swim": 0.22, "bike": 0.45, "run": 0.33}, 1),
    "70.3": ({"swim": 0.18, "bike": 0.52, "run": 0.30}, 2),
    "ironman": ({"swim": 0.15, "bike": 0.55, "run": 0.30}, 3),
    "5k": ({"run": 1.0}, 1),
    "10k": ({"run": 1.0}, 1),
    "half": ({"run": 1.0}, 2),
    "marathon": ({"run": 1.0}, 2),
    "gran-fondo": ({"bike": 1.0}, 1),
    "tt": ({"bike": 1.0}, 1),
}
TAPER_PCTS = {1: [0.45], 2: [0.60, 0.35], 3: [0.75, 0.55, 0.35]}


def half(x):
    return round(x * 2) / 2


def split_hours(total, split):
    """Per-sport hours in quarter hours that add up exactly to total."""
    out = {s: round(total * f * 4) / 4 for s, f in split.items()}
    diff = round((total - sum(out.values())) * 4) / 4
    if diff:
        biggest = max(split, key=split.get)
        out[biggest] = round((out[biggest] + diff) * 4) / 4
    return out


def monday(d):
    return d - dt.timedelta(days=d.weekday())


def parse_split(text):
    out = {}
    for part in text.split(","):
        k, v = part.split("=")
        out[k.strip()] = float(v)
    total = sum(out.values())
    return {k: v / total for k, v in out.items()}


def build_plan(start, race, start_hours, peak_hours, race_type="70.3", peak_weeks=3,
               recovery_every=4, recovery_pct=0.65, taper_weeks=None, max_ramp=0.15, split=None,
               run_max_hours=None, run_ramp=0.10, run_start_hours=None):
    warnings = []
    rt = race_type.lower()
    default_split, default_taper = RACE_DEFAULTS.get(rt, ({"swim": 0.18, "bike": 0.52, "run": 0.30}, 2))
    if rt not in RACE_DEFAULTS:
        warnings.append(f"Unknown race type '{race_type}', used 70.3 defaults.")
    split = split or default_split
    taper_weeks = default_taper if taper_weeks is None else taper_weeks

    first = monday(start)
    if first != start:
        warnings.append(f"Start {start} is not a Monday; plan starts on Monday {first}.")
    race_monday = monday(race)
    n_weeks = (race_monday - first).days // 7 + 1
    if n_weeks < taper_weeks + 2:
        raise SystemExit(f"Only {n_weeks} weeks between start and race: too short for a plan with a {taper_weeks}-week taper.")
    n_build = n_weeks - taper_weeks

    # Mark recovery weeks inside the build, never the last build week.
    kinds = []
    for i in range(n_build):
        is_rec = recovery_every > 1 and (i + 1) % recovery_every == 0 and i != n_build - 1
        kinds.append("recovery" if is_rec else "load")
    load_idx = [i for i, k in enumerate(kinds) if k == "load"]
    peak_weeks = max(1, min(peak_weeks, len(load_idx)))
    n_ramp = len(load_idx) - peak_weeks

    hours = [0.0] * n_weeks
    prev = start_hours
    reached_peak = None
    for j, i in enumerate(load_idx):
        if j < n_ramp:
            target = start_hours + (peak_hours - start_hours) * (j / n_ramp) if n_ramp else peak_hours
        else:
            target = peak_hours
        if j == 0:
            h = half(start_hours)
        else:
            cap = prev * (1 + max_ramp)
            # round down when the ramp cap binds so rounding never breaks it
            h = math.floor(cap * 2) / 2 if target > cap else half(target)
        hours[i] = h
        prev = h
    for i, k in enumerate(kinds):
        if k == "recovery":
            before = max((hours[x] for x in range(i) if kinds[x] == "load"), default=start_hours)
            hours[i] = half(before * recovery_pct)
    peak_reached = max(hours[i] for i in load_idx)
    if peak_reached < peak_hours - 0.25:
        warnings.append(f"With a {int(max_ramp * 100)}% weekly ramp the plan only reaches {peak_reached} h, not {peak_hours} h. "
                        "Start higher, allow more weeks, or accept the lower peak.")
    for t, pct in enumerate(TAPER_PCTS.get(taper_weeks, [0.6] * (taper_weeks - 1) + [0.35])):
        hours[n_build + t] = half(peak_reached * pct)

    # Phases
    weeks = []
    n_load_ramp_weeks = load_idx[n_ramp] if n_ramp < len(load_idx) else n_build
    base_end = max(1, math.ceil(n_build / 3))
    for i in range(n_weeks):
        wk_start = first + dt.timedelta(weeks=i)
        if i >= n_build:
            phase = "Race week" if i == n_weeks - 1 else "Taper"
        elif kinds[i] == "recovery":
            phase = "Recovery"
        elif i in load_idx[n_ramp:]:
            phase = "Peak"
        elif i < base_end:
            phase = "Base"
        else:
            phase = "Build"
        notes = []
        if i == 0:
            notes.append("baseline tests")
        if phase == "Recovery":
            notes.append("retests")
        if phase == "Peak" and len([w for w in weeks if w["phase"] == "Peak"]) >= 1 and len(split) > 1:
            notes.append("race simulation")
        if phase == "Race week":
            notes.append(f"race {race}; hours include the race")
        by_sport = split_hours(hours[i], split)
        weeks.append({"week": i + 1, "start": wk_start.isoformat(), "phase": phase,
                      "hours": hours[i], "by_sport_hours": by_sport, "notes": ", ".join(notes)})

    # Running grows more slowly than total volume: cap it and move the excess to the other sports.
    if "run" in split:
        # anchor week 1 running to what the athlete has actually been running
        prev_run = None if run_start_hours is None else run_start_hours
        for i, w in enumerate(weeks):
            bs = w["by_sport_hours"]
            want = bs["run"]
            limit = want
            if run_max_hours is not None:
                limit = min(limit, run_max_hours)
            if w["phase"] in ("Base", "Build", "Peak") and prev_run is not None:
                limit = min(limit, max(prev_run + 0.25, math.floor(prev_run * (1 + run_ramp) * 4) / 4))
            limit = max(0.0, math.floor(limit * 4) / 4) if limit < want else want
            if limit < want:
                others = {k: v for k, v in split.items() if k != "run"}
                if others:
                    moved = split_hours(want - limit, {k: v / sum(others.values()) for k, v in others.items()})
                    for k, v in moved.items():
                        bs[k] = round((bs[k] + v) * 4) / 4
                    bs["run"] = limit
                else:
                    bs["run"] = limit
                    w["hours"] = limit
                    hours[i] = limit
            if w["phase"] in ("Base", "Build", "Peak"):
                prev_run = bs["run"]
        if len(split) == 1:
            peak_reached = max(w["hours"] for w in weeks)
            if run_start_hours is not None and weeks[0]["hours"] < start_hours:
                warnings.append("Running is limited by --run-start-hours, so weekly hours start lower than "
                                f"{start_hours:g} h. Add easy cross-training with --split (e.g. \"run=0.6,bike=0.4\") to keep the total.")

    # Only weeks that actually reach the peak are called Peak.
    at_peak = [w for w in weeks if w["phase"] == "Peak" and w["hours"] >= peak_hours - 0.25]
    for w in weeks:
        if w["phase"] == "Peak" and w not in at_peak:
            w["phase"] = "Build"
            w["notes"] = w["notes"].replace("race simulation", "").strip(", ")
    if len(at_peak) < peak_weeks and peak_reached >= peak_hours - 0.25:
        warnings.append(f"Only {len(at_peak)} week(s) reach {peak_hours:g} h, not {peak_weeks}. "
                        "Start higher, allow more weeks or a larger --max-ramp, or accept fewer peak weeks.")

    # Ramp check between consecutive loading weeks
    for a, b in zip(load_idx, load_idx[1:]):
        if hours[a] and hours[b] / hours[a] - 1 > max_ramp + 0.01:
            warnings.append(f"Week {b + 1} rises more than {int(max_ramp * 100)}% over week {a + 1}.")
    return {
        "race": race.isoformat(), "race_type": race_type, "weeks_total": n_weeks,
        "split": split, "taper_weeks": taper_weeks, "peak_hours_reached": peak_reached,
        "total_hours": round(sum(hours), 1), "weeks": weeks, "warnings": warnings,
    }


def to_markdown(plan):
    sports = list(plan["split"].keys())
    head = "| Week | Starts | Phase | Hours | " + " | ".join(s.capitalize() for s in sports) + " | Notes |"
    sep = "| " + " | ".join(["---"] * (5 + len(sports))) + " |"
    rows = [head, sep]
    for w in plan["weeks"]:
        d = dt.date.fromisoformat(w["start"]).strftime("%b %d")
        cells = [str(w["week"]), d, w["phase"], f"{w['hours']:g}"] + [f"{w['by_sport_hours'][s]:g}" for s in sports] + [w["notes"]]
        rows.append("| " + " | ".join(cells) + " |")
    rows.append(f"\nTotal: {plan['total_hours']:g} h over {plan['weeks_total']} weeks. Peak week {plan['peak_hours_reached']:g} h.")
    if plan["warnings"]:
        rows.append("\nWarnings:\n" + "\n".join(f"- {x}" for x in plan["warnings"]))
    return "\n".join(rows) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--start", required=True, help="first day of the plan, YYYY-MM-DD (snapped to its Monday)")
    ap.add_argument("--race", required=True, help="race day, YYYY-MM-DD")
    ap.add_argument("--race-type", default="70.3")
    ap.add_argument("--start-hours", type=float, required=True, help="hours in week 1 (swim/bike/run only)")
    ap.add_argument("--peak-hours", type=float, required=True, help="hours in the biggest weeks")
    ap.add_argument("--peak-weeks", type=int, default=3, help="how many loading weeks at the peak (default 3)")
    ap.add_argument("--recovery-every", type=int, default=4, help="every Nth week is a recovery week (default 4; 0 = none)")
    ap.add_argument("--recovery-pct", type=float, default=0.65, help="recovery week as a share of the week before (default 0.65)")
    ap.add_argument("--taper-weeks", type=int, help="taper length including race week (default by race type)")
    ap.add_argument("--max-ramp", type=float, default=0.15, help="max rise per loading week (default 0.15)")
    ap.add_argument("--split", help='sport split, e.g. "swim=0.2,bike=0.5,run=0.3"')
    ap.add_argument("--run-max-hours", type=float, help="cap on weekly running hours (excess goes to the other sports)")
    ap.add_argument("--run-start-hours", type=float, help="weekly running hours the athlete has been doing lately; week 1 running starts at most 10%% (or 15 min) above it")
    ap.add_argument("--run-ramp", type=float, default=0.10, help="max rise in running hours per loading week (default 0.10, or 15 min if that is more)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    plan = build_plan(
        dt.date.fromisoformat(a.start), dt.date.fromisoformat(a.race), a.start_hours, a.peak_hours,
        race_type=a.race_type, peak_weeks=a.peak_weeks, recovery_every=a.recovery_every,
        recovery_pct=a.recovery_pct, taper_weeks=a.taper_weeks, max_ramp=a.max_ramp,
        split=parse_split(a.split) if a.split else None,
        run_max_hours=a.run_max_hours, run_ramp=a.run_ramp, run_start_hours=a.run_start_hours)
    sys.stdout.write(json.dumps(plan, indent=2) + "\n" if a.json else to_markdown(plan))
    return plan


if __name__ == "__main__":
    main()
