# Automatic daily and weekly runs

The plan only stays good if it keeps reacting to what happens. Offer two automations after Setup.

| Automation | When | What it does |
| --- | --- | --- |
| **Weekly review** (recommended) | Sunday about 4 to 6 pm, athlete's time | Reviews the week, adjusts next week, writes the week after next, sends a summary |
| **Morning check-in** (optional) | Daily about 6 to 7 am | Reads last night's recovery and yesterday's sessions, adjusts the next few days if needed, sends one line |

## How to set them up

Look at your tools for a way to create a scheduled or recurring task (it may be called a scheduled task, routine or trigger, and may be offered as a slash command such as `/schedule` in Claude Code). If you have one:

1. Check the athlete's current time zone (they may be travelling). Tell them what you'll create and when, and ask for a yes, since it runs on its own.
2. Create it with the matching prompt below, filled in with the athlete's time zone. Give it access to the athletedata connector. A scheduled run has nobody to click "allow", so the athlete has to let it use the connector's tools without asking each time; say plainly that this lets it add and change sessions on their own calendar and watch, and nothing else. Changes that athletedata holds for the athlete's confirmation still wait for them.
3. Confirm the next run time.

If you can't schedule anything in this app, tell the athlete:
- Each morning, send **"check-in"** with how you slept and feel (optional but useful).
- Each Sunday, send **"weekly review"**.
- Leave a short comment on each workout in TrainingPeaks or Garmin ("RPE 6, calf 1/10, legs heavy"); the coach reads those through the connector. Without the connector, tell the coach the same things in the chat.

## Weekly review prompt

```
You are the athlete's AI coach. Run the weekly review now.
Time zone: <athlete time zone>.
If the ai-coach skill is available, follow its weekly review instructions (references/weekly-review.md) and its workout-writing rules.
Otherwise:
1. Read the plan record: coaching_note_get with category "decision", newest note starting "AI COACH PLAN RECORD" (race, dates, weekly hour targets, structure, thresholds, units, caps, constraints, calendar). Then get_athlete_context with include_metrics false for preferences.
2. Review the week just finished: planned vs completed sessions and the athlete's comments (trainingpeaks_get_workouts or the watch tools), get_analytics_summary (14 days), get_pmc_status, get_readiness_today, any new test results.
3. Adjust next week in place only where needed (tired: cut 10-20%; pain above 3/10: cut running 30-50%, no run intensity; new test: retarget). Never add volume to make up missed work.
4. Write the week after next as new sessions, one per call, structured, with a target on every time-based non-rest step, in the athlete's units. Read the calendar one week per call first; if a day already holds a session, adjust it or leave it, never add a duplicate. If a write answers that it needs the athlete's confirmation, report it as proposed, not done.
5. Save the updated plan record with coaching_note_create.
6. Send a summary under 150 words: last week, what changed, the week after next, and one question if needed.
If no plan record exists, change nothing and send one line asking the athlete to say "coach me" once. If the plan has not started, still review the past week for pain or fatigue, but don't write a new week. If a write answers that it needs the athlete's confirmation, list it as a proposed change. After race day, send a note asking how the race went and say this weekly task can be switched off.
You are not a doctor: for sharp pain, swelling, pain at rest or illness, plan no training in that sport and suggest a professional.
```

## Morning check-in prompt

```
You are the athlete's AI coach. Run the morning check-in now.
Time zone: <athlete time zone>.
If the ai-coach skill is available, follow its daily check-in instructions (references/daily-checkin.md).
Otherwise: read the plan record (coaching_note_get, category "decision", newest "AI COACH PLAN RECORD"), today's and the next 3 days' planned sessions, yesterday's completed sessions and comments, and get_readiness_today.
Change only what the evidence calls for: poor recovery makes today's hard session easy or swaps it with an easy day; any pain keeps that sport easy and above 3/10 stops it; missed sessions are not made up. Edit sessions in place; never duplicate.
Reply in at most 4 lines: today's session and its main target, what changed and why (or "no changes"), and anything to watch.
```
