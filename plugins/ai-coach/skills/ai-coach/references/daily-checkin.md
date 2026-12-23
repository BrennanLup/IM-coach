# Daily check-in

The athlete tells you how they are or what they did ("slept 5 h, legs heavy", "skipped the swim", "calf 4/10 after the run", "did 4:37/km at 152 bpm"), or a scheduled morning run starts this. Your job: decide whether today and the next two or three days still make sense, change only what needs changing, and reply in a few lines.

## 1. Read

- The plan record (`coaching_note_get`, `category: "decision"`, newest note starting `AI COACH PLAN RECORD`) and `get_athlete_context` with `include_metrics: false` (constraints, preferences).
- Today's and the next 3 days' sessions: `trainingpeaks_get_workouts` (or `list_workouts_on_watch` / `get_planned_workouts` if they don't use TrainingPeaks).
- Yesterday's completed sessions and how they went: `get_activity_detail` for the date (or `terra_get_activities` with provider "trainingpeaks"), including heart rate vs pace/power and any comments on the workout.
- Recovery: `get_readiness_today` (HRV, resting HR, sleep, readiness verdict). Treat a missing night of data as missing, not as bad. When the athlete's own report disagrees with the device (they say 6 hours, the watch says 8), go by what they say about how they feel.
- No plan record yet: still do the check-in from the calendar and the data, and offer "coach me" to finish setup (see SKILL.md).

## 2. Decide

Use the smallest change that fits. In order of preference: keep as is, make today easier or shorter, swap two days, replace a session with an easier one, remove one.

| Signal | Change |
| --- | --- |
| Feels good, readiness normal, yesterday as planned | Nothing. Confirm today's session in one line and give its key target. |
| Poor night, readiness "easy" or "rest", or "legs heavy" | Today's quality session becomes easy, or swap it with the next easy day. Keep the duration roughly the same. |
| Resting HR up 5+ bpm, HRV clearly down 3+ days, or tired for several days | Make the next 2 to 3 days easy and tell the weekly review to cut next week 10 to 20%. |
| Missed a session | Don't make it up. If it was a key session (long ride, long run, the week's main quality), move it only if a later easy day can take it without stacking two hard days. |
| Pain 1 to 3/10 | That sport stays easy (no reps, no race pace) until it's pain-free during and the next morning; check again tomorrow. |
| Pain above 3/10, or worse the next morning | Replace that sport's sessions for the next days with equal-time easy alternatives (spin, swim, pool run), no intensity; follow the pain rules. Red flags: no training, see a professional. |
| Ill | Rest; no hard sessions until 2 to 3 days symptom-free. |
| A session went much better than the targets (e.g. faster pace at the same HR) | Note it; don't change thresholds from one session. Flag it for the weekly review or a test. |
| Life: travel, a late meeting, no pool | Move or shorten the session to fit; keep the week's key sessions if possible. |

## 3. Change the calendar

Follow `references/workout-writing.md`: edit in place, move rather than delete and recreate, never duplicate, a target on every non-rest step. For something that only lives on the watch, `update_workout_on_watch`.

If the athlete agreed to a lasting change ("runs by heart rate from now on", "rest day Friday instead"), save it with `athlete_preference_update`, and record decisions with `coaching_note_create` so the weekly review knows.

## 4. Reply

Three to six lines:
- What today looks like now (or "today stays as planned") with its main target.
- What you changed and why, in one sentence each.
- Anything they should watch ("stop if the calf goes above 3/10").
- At most one question.

Scheduled morning check-ins should stay silent-short when nothing changed: one line with today's session.
