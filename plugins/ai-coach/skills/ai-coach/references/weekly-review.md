# Weekly review

Runs every week, normally Sunday evening, by hand ("weekly review") or as a scheduled task. The calendar should always hold the next **two** weeks. Each review:

A) reviews the week just finished,
B) adjusts **next week** (already on the calendar) to how the athlete is doing,
C) writes the **week after next** as new sessions,
D) sends a short summary.

## Timing

Work from today's date in the athlete's time zone. "Next week" is the Monday-to-Sunday starting tomorrow (or the coming Monday); "week after next" is the one after it. Only touch weeks inside the plan (from the plan record).

- Plan hasn't started and both weeks are already written: still do the review (step 1) and the load decision (step 2), because pain or fatigue before day 1 changes week 1. Skip writing a new week. If nothing needs changing, send one line ("Your plan starts Monday <date>; weeks 1 and 2 are on your calendar").
- No plan record: in a scheduled run, change nothing and send one or two lines (anything urgent, and "say 'coach me' once to finish setting up").
- Race week is written by the review two weeks before it. After the race, send a good-luck or congratulations note, ask for their result and how it went, and, if this review runs on a schedule, turn the schedule off (or tell the athlete it can be turned off).

## 1. Review the week just finished

- The plan record: `coaching_note_get` (`category: "decision"`, `limit: 20`), newest note starting `AI COACH PLAN RECORD`. Also `get_athlete_context` with `include_metrics: false` for preferences and constraints, and `coaching_note_get` for decisions since the record.
- `trainingpeaks_get_workouts` **one week per call** (last week, next week, the week after next), without `include_structure`: what was planned, what was completed, the athlete's comments, and what already sits on the next two weeks. Check `omitted_workouts` and `unmanaged_planned_days`. Without TrainingPeaks: `list_workouts_on_watch` and `get_activity_detail` per day.
- `trainingpeaks_get_profile` for the thresholds in their TrainingPeaks.
- `get_analytics_summary` (days 14), `get_pmc_status`, `get_readiness_today`, HRV/resting HR/sleep trend.
- New test results (`get_performance_estimates`, test sessions and their comments).
- For runs, heart rate against pace; for rides, heart rate against power. Faster at the same heart rate means fitness is improving; say so.

Judge four things: **compliance** (sessions done vs planned, key sessions especially), **fatigue** (TSB below about -25, HRV suppressed 3+ days, resting HR up 5+ bpm, poor sleep, high HR on easy sessions), **pain** (any mention of pain, a session cut short), and **how they say they feel**.

## 2. Decide the load

- Normal: follow the target hours in the plan record.
- Missed more than 2 key sessions, or tired by the signals above: cut next week 10 to 20%, keep one quality session per sport; write the week after next at or below last week's actual volume.
- Pain above 3/10 or a run stopped for pain: cut running 30 to 50% in both weeks, no run intensity, replace with equal-time easy spins or pool runs, and say so clearly.
- After a test: recalculate every target from the new numbers (`scripts/zones.py`) and edit next week to match. Update the plan record. Ask the athlete to update their thresholds in TrainingPeaks settings.
- Never add volume beyond the plan to make up missed work. Never go above the plan's targets because a week went well; going well means the plan is working.

## 3. Adjust next week, then write the week after next

- Next week: edit sessions in place only where the review calls for it. If nothing needs changing, leave it. If it's missing, create it.
- Week after next: create each session following `references/workout-writing.md`. If a day already holds a session (one the athlete added, or one kept from before the plan), don't add a second: adjust it in place if it fits the plan's slot, otherwise leave it and mention it in the summary. Include the daily rehab or strength routine if the athlete has one; for those, check both TrainingPeaks and `list_workouts_on_watch` for the same date and title before pushing. athletedata removes most past pushed workouts from Garmin by itself; if the watch is full, delete past ones with `delete_workout_from_watch` following that tool's notes.
- Keep the weekly structure from the plan record. Progress the key sessions sensibly (e.g. 2 x 20 sweet spot to 2 x 25 or 3 x 15 to 20; 16 x 100 CSS to 20 x 100 or 5 x 300).
- Read the calendar back and note anything that didn't land.
- Save an updated plan record (`coaching_note_create`, same format, new "Written by the coach through" date) only if something in it changed; otherwise leave it.
- If a write tool answers that a change needs the athlete's confirmation, it didn't happen: list it under "proposed changes" in the summary instead of reporting it as done.

## 4. Summary (under 150 words)

1. Last week in one line: hours, sessions completed, anything notable.
2. What changed in next week and why, or "next week unchanged".
3. The week after next in one line: focus, hours, key sessions.
4. One question if you need their input (e.g. how the calf feels, test results).

If TrainingPeaks refused to schedule ahead (402 on a Basic account), say so and list the week in the message instead.
