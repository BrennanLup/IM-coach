#!/usr/bin/env python3
"""Training zones and workout-ready target bands from an athlete's thresholds.

Give any subset of thresholds; each sport is computed only if its inputs are present.

Examples:
  python zones.py --ftp 300 --run-threshold 4:33 --lthr 168 --css 1:33 --pool yd
  python zones.py --css 1:42 --pool m --race 70.3 --json

Outputs Markdown (default) or JSON (--json). Every band also comes in the units the
athletedata workout tools take: watts (targetPowerWatts), bpm (targetHrBpm),
seconds per km (targetPaceSecPerKm, also used for swim pace).
"""
import argparse
import json
import sys

YARD = 0.9144


def parse_pace(text):
    """'4:33' or '273' -> seconds (float)."""
    text = str(text).strip()
    if ":" in text:
        m, s = text.split(":", 1)
        return int(m) * 60 + float(s)
    return float(text)


def fmt_pace(sec):
    sec = int(round(sec))
    return f"{sec // 60}:{sec % 60:02d}"


# Coggan power zones, % of FTP
BIKE_ZONES = [
    ("Z1 Recovery", 0, 55),
    ("Z2 Endurance", 56, 75),
    ("Z3 Tempo", 76, 87),
    ("Sweet spot", 88, 94),
    ("Z4 Threshold", 95, 105),
    ("Z5 VO2max", 106, 120),
    ("Z6 Anaerobic", 121, 150),
]

# Race bike intensity, % of FTP
RACE_BIKE = {
    "sprint": (88, 95), "olympic": (85, 92), "70.3": (76, 82),
    "ironman": (65, 75), "gran-fondo": (70, 80), "tt-40k": (95, 102),
}
# Race run speed as a fraction of threshold speed
RACE_RUN = {
    "sprint": (0.95, 1.00), "olympic": (0.93, 0.98), "70.3": (0.87, 0.92),
    "ironman": (0.80, 0.85), "5k": (1.03, 1.06), "10k": (0.98, 1.01),
    "half": (0.95, 0.97), "marathon": (0.88, 0.92),
}

# Joe Friel run heart-rate zones, % of LTHR
RUN_HR = [
    ("Z1 Recovery", 0, 84.9), ("Z2 Aerobic", 85, 89), ("Z3 Tempo", 90, 94),
    ("Z4 Sub-threshold", 95, 99), ("Z5a Threshold", 100, 102),
    ("Z5b VO2max", 103, 106), ("Z5c Anaerobic", 106.5, 115),
]
# Joe Friel run pace zones, pace as % of threshold pace (higher = slower)
RUN_PACE = [
    ("Z1 Recovery", 129, 150), ("Z2 Aerobic", 114, 129), ("Z3 Tempo", 106, 113),
    ("Z4 Sub-threshold", 101, 105), ("Z5a Threshold", 97, 100),
    ("Z5b VO2max", 90, 96), ("Z5c Anaerobic", 80, 89),
]
# Practical HR bands used in plans, % of LTHR
RUN_HR_PRACTICAL = [
    ("Warm-up / cool-down / off the bike", 75, 87),
    ("Easy / long / brick", 81, 89),
    ("Sub-threshold reps (Norwegian style)", 90, 96),
    ("Threshold ceiling", 97, 102),
]

# Swim bands: seconds per 100 relative to CSS (low, high)
SWIM_BANDS = [
    ("Easy / drill", 12, 21), ("Easy-steady", 7, 15), ("Steady", 5, 9),
    ("Pull", 5, 11), ("Build", 2, 7), ("CSS", -2, 2), ("Fast / time trial", -13, -1),
]


def bike(ftp, race):
    out = {"ftp_w": int(round(ftp)), "zones": []}
    for name, lo, hi in BIKE_ZONES:
        out["zones"].append({"zone": name, "pct_ftp": [lo, hi],
                             "targetPowerWatts": [round(ftp * lo / 100), round(ftp * hi / 100)]})
    if race in RACE_BIKE:
        lo, hi = RACE_BIKE[race]
        out["race"] = {"race": race, "pct_ftp": [lo, hi],
                       "targetPowerWatts": [round(ftp * lo / 100), round(ftp * hi / 100)]}
    return out


def hr_zones(lthr, table):
    """Contiguous bpm zones: each zone starts at its % of LTHR and ends one beat below the next."""
    lows = [0 if lo == 0 else round(lthr * lo / 100) for _, lo, _ in table]
    zones = []
    for i, (n, lo, hi) in enumerate(table):
        top = lows[i + 1] - 1 if i + 1 < len(table) else round(lthr * hi / 100)
        zones.append({"zone": n, "pct_lthr": [lo, hi], "targetHrBpm": [lows[i], top]})
    return zones


# Joe Friel cycling heart-rate zones, % of cycling LTHR
BIKE_HR = [
    ("Z1 Recovery", 0, 80.9), ("Z2 Aerobic", 81, 89), ("Z3 Tempo", 90, 93),
    ("Z4 Sub-threshold", 94, 99), ("Z5a Threshold", 100, 102),
    ("Z5b VO2max", 103, 106), ("Z5c Anaerobic", 106.5, 115),
]


def bike_hr(lthr):
    return {"lthr_bpm": int(round(lthr)), "zones": hr_zones(lthr, BIKE_HR)}


def widen(band, min_width):
    lo, hi = band
    short = min_width - (hi - lo)
    if short > 0:
        lo -= short // 2
        hi += short - short // 2
    return [lo, hi]


def run_hr(lthr, min_width=0):
    zones = hr_zones(lthr, RUN_HR)
    practical = [{"use": n, "targetHrBpm": widen([round(lthr * lo / 100), round(lthr * hi / 100)], min_width)}
                 for n, lo, hi in RUN_HR_PRACTICAL]
    return {"lthr_bpm": int(round(lthr)), "zones": zones, "plan_bands": practical}


def run_pace(threshold_sec, race):
    zones = []
    for n, lo, hi in RUN_PACE:
        fast, slow = threshold_sec * lo / 100, threshold_sec * hi / 100
        zones.append({"zone": n, "pace_per_km": [fmt_pace(fast), fmt_pace(slow)],
                      "targetPaceSecPerKm": [round(fast), round(slow)]})
    out = {"threshold_pace_per_km": fmt_pace(threshold_sec), "zones": zones}
    if race in RACE_RUN:
        flo, fhi = RACE_RUN[race]
        fast, slow = threshold_sec / fhi, threshold_sec / flo
        out["race"] = {"race": race, "pace_per_km": [fmt_pace(fast), fmt_pace(slow)],
                       "targetPaceSecPerKm": [round(fast), round(slow)]}
    return out


def swim(css_sec, pool):
    """css_sec is per 100 of the pool unit ('m' or 'yd')."""
    per100_m = css_sec / YARD if pool == "yd" else css_sec
    bands = []
    for n, lo, hi in SWIM_BANDS:
        a, b = css_sec + lo, css_sec + hi
        to_km = (lambda s: s / (0.1 * YARD)) if pool == "yd" else (lambda s: s * 10)
        bands.append({"band": n, f"pace_per_100{pool}": [fmt_pace(a), fmt_pace(b)],
                      "targetPaceSecPerKm": [round(to_km(a)), round(to_km(b))]})
    out = {"css": f"{fmt_pace(css_sec)}/100{pool}", "css_per_100m": fmt_pace(per100_m),
           "pool": pool, "bands": bands}
    if pool == "yd":
        out["yards_to_distanceMeters"] = {str(y): round(y * YARD) for y in (25, 50, 75, 100, 150, 200, 300, 400, 500, 1000)}
    return out


def to_markdown(res):
    lines = []
    if "bike" in res:
        b = res["bike"]
        lines += [f"## Bike (FTP {b['ftp_w']} W)", "", "| Zone | % FTP | Watts |", "| --- | --- | --- |"]
        for z in b["zones"]:
            lo, hi = z["targetPowerWatts"]
            lines.append(f"| {z['zone']} | {z['pct_ftp'][0]}-{z['pct_ftp'][1]}% | {lo}-{hi} W |")
        if "race" in b:
            r = b["race"]
            lines.append(f"\nRace watts ({r['race']}): {r['targetPowerWatts'][0]}-{r['targetPowerWatts'][1]} W ({r['pct_ftp'][0]}-{r['pct_ftp'][1]}% FTP)")
        lines.append("")
    if "run_hr" in res:
        h = res["run_hr"]
        lines += [f"## Run heart rate (LTHR {h['lthr_bpm']} bpm)", "", "| Zone | bpm |", "| --- | --- |"]
        for z in h["zones"]:
            lo, hi = z["targetHrBpm"]
            lines.append(f"| {z['zone']} | {'under ' + str(hi + 1) if lo == 0 else f'{lo}-{hi}'} |")
        lines += ["", "Plan bands:"] + [f"- {p['use']}: {p['targetHrBpm'][0]}-{p['targetHrBpm'][1]} bpm" for p in h["plan_bands"]] + [""]
    if "bike_hr" in res:
        h = res["bike_hr"]
        lines += [f"## Bike heart rate (cycling LTHR {h['lthr_bpm']} bpm)", "", "| Zone | bpm |", "| --- | --- |"]
        for z in h["zones"]:
            lo, hi = z["targetHrBpm"]
            lines.append(f"| {z['zone']} | {'under ' + str(hi + 1) if lo == 0 else f'{lo}-{hi}'} |")
        lines.append("")
    if "run_pace" in res:
        p = res["run_pace"]
        lines += [f"## Run pace (threshold {p['threshold_pace_per_km']}/km)", "", "| Zone | Pace /km |", "| --- | --- |"]
        for z in p["zones"]:
            lines.append(f"| {z['zone']} | {z['pace_per_km'][0]}-{z['pace_per_km'][1]} |")
        if "race" in p:
            r = p["race"]
            lines.append(f"\nRace pace ({r['race']}): {r['pace_per_km'][0]}-{r['pace_per_km'][1]}/km")
        lines.append("")
    if "swim" in res:
        s = res["swim"]
        u = s["pool"]
        lines += [f"## Swim (CSS {s['css']}, {s['css_per_100m']}/100m)", "", f"| Band | Pace /100{u} | targetPaceSecPerKm |", "| --- | --- | --- |"]
        for bnd in s["bands"]:
            a, b = bnd[f"pace_per_100{u}"]
            lines.append(f"| {bnd['band']} | {a}-{b} | {bnd['targetPaceSecPerKm']} |")
        if "yards_to_distanceMeters" in s:
            lines.append("\nYards to distanceMeters: " + ", ".join(f"{k} yd = {v}" for k, v in s["yards_to_distanceMeters"].items()))
        lines.append("")
    return "\n".join(lines).strip() + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ftp", type=float, help="bike FTP in watts")
    ap.add_argument("--run-threshold", help="run threshold pace per km, e.g. 4:33")
    ap.add_argument("--lthr", type=float, help="run lactate threshold heart rate, bpm")
    ap.add_argument("--bike-lthr", type=float, help="cycling lactate threshold heart rate, bpm (for riding by heart rate)")
    ap.add_argument("--css", help="swim critical swim speed per 100 of the pool unit, e.g. 1:33")
    ap.add_argument("--pool", choices=["m", "yd"], default="m", help="pool unit for --css (default m)")
    ap.add_argument("--min-width", type=int, default=0, help="widen the run plan HR bands to at least this many bpm (the athlete's saved minimum, often 12)")
    ap.add_argument("--race", help="race type for race targets: sprint, olympic, 70.3, ironman, 5k, 10k, half, marathon, gran-fondo, tt-40k")
    ap.add_argument("--json", action="store_true", help="print JSON instead of Markdown")
    a = ap.parse_args(argv)
    if not any([a.ftp, a.run_threshold, a.lthr, a.css, a.bike_lthr]):
        ap.error("give at least one of --ftp, --run-threshold, --lthr, --bike-lthr, --css")
    race = (a.race or "").lower()
    res = {}
    if a.ftp:
        res["bike"] = bike(a.ftp, race)
    if a.lthr:
        res["run_hr"] = run_hr(a.lthr, a.min_width)
    if a.bike_lthr:
        res["bike_hr"] = bike_hr(a.bike_lthr)
    if a.run_threshold:
        res["run_pace"] = run_pace(parse_pace(a.run_threshold), race)
    if a.css:
        res["swim"] = swim(parse_pace(a.css), a.pool)
    sys.stdout.write(json.dumps(res, indent=2) + "\n" if a.json else to_markdown(res))
    return res


if __name__ == "__main__":
    main()
