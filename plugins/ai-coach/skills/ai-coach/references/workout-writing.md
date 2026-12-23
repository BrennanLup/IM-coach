# Writing workouts to the calendar and the watch

Getting a session onto the athlete's watch with the right targets is where most things go wrong. These rules come from real failures; follow them exactly.

## Choose the destination

Check `get_connection_status` and the plan record.

| Athlete has | Write sessions with | Notes |
| --- | --- | --- |
| TrainingPeaks **Premium** linked to their watch | `trainingpeaks_create_workout`, `trainingpeaks_edit_workout`, `trainingpeaks_move_workout`, `trainingpeaks_delete_workout` | TrainingPeaks syncs swim/bike/run to the watch. Don't also push those to the watch directly, or they get duplicates. |
| TrainingPeaks **Basic** (free) | Write **today and tomorrow** to TrainingPeaks; push the rest of the week straight to the watch with `push_workout_to_watch`, or list the week in the message | Basic answers HTTP 402 for anything more than a day ahead. That's their paywall; retrying won't fix it. Say so once. |
| Garmin / COROS / Suunto / Apple Watch, no TrainingPeaks | `push_workout_to_watch` (pass `provider`) | Push only the days ahead they need (this week and next). Before a batch, `list_workouts_on_watch` and delete past ones with `delete_workout_from_watch`, because watches have a workout cap. |
| intervals.icu | `intervals_upsert_workout` (read its schema first) | Free calendar that syncs to many watches. |
| Nothing to write to | A written plan in the chat or a document | Offer a calendar later. |

If a human coach writes their TrainingPeaks plan, don't write over it.

## Rules for every session

1. **One session per call, never a duplicate.** Check the day first. Read a week at a time (`trainingpeaks_get_workouts` with `start_date`/`end_date` one week apart, without `include_structure`), because wide reads are cut off; check `omitted_workouts` and use `unmanaged_planned_days`. For anything that goes straight to the watch (strength, rehab, or everything when there's no TrainingPeaks), also check `list_workouts_on_watch` for that date and title: `push_workout_to_watch` adds a new copy on every call. If the day already holds a matching session, edit it instead of adding one.
2. **Change in place.** `trainingpeaks_edit_workout` with the `trainingpeaks_workout_id` from `trainingpeaks_get_workouts` (its `workout_blocks` replace the steps in place), `trainingpeaks_move_workout` to change the day, or `update_workout_on_watch`. Never create-and-delete to change one. If the tool answers that the change needs the athlete's confirmation, nothing changed yet (see SKILL.md).
3. **Structured steps with targets.** Every time-based non-rest step needs a target: a time step without one shows as "00:00" in TrainingPeaks, and a session TrainingPeaks can't structure doesn't reach the watch. Rests need none. Distance-based swim steps may go without one (drills especially), but give main-set and steady swim steps pace bands so TrainingPeaks can score the session.
4. **Title, description and intent.** Title says what it is ("Sweet spot 2 x 20"). Description gives distance/time, the targets in plain words, the purpose, and any condition ("only if calf is 2/10 or less this morning, otherwise 45 min easy spin").
5. **Tests are structured too.** All-out efforts use `freeEffort: true` or `endOnLap: true` steps with targets on the warm-up and openers, so the test still syncs. A notes-only test never reaches the watch.
6. **Read back** what you wrote at the end of a batch (a short window with `include_structure: true`) and report anything that didn't land.

## Units and targets by sport

**Bike**
- Use absolute watts (`targetPowerWatts`) from the FTP in the plan record. This keeps targets right even when the FTP in TrainingPeaks or on the watch is out of date. Without a power meter (or on a gym bike), use heart rate from `zones.py --bike-lthr` (cycling LTHR is usually a few beats below running LTHR) or RPE.
- Ride steps by time (`durationSec`), not distance.
- Bands: easy/Z2 56 to 75% FTP, tempo 76 to 87%, sweet spot 88 to 94%, threshold 95 to 105%, VO2 106 to 120%. `scripts/zones.py` prints them in watts.

**Run**
- By heart rate if the athlete prefers (`targetHrBpm`), with a rough pace in the description. Bands are at least as wide as the athlete's saved minimum (`get_athlete_context` HR target preferences; 12 bpm if none is set). TrainingPeaks stores HR as a % of the threshold HR in the athlete's own TrainingPeaks zones, so make sure their TrainingPeaks LTHR is set (ask them to set it if `trainingpeaks_get_profile` shows none).
- By pace (`targetPaceSecPerKm`, bands at least 15 s wide) for reps of 90 s or shorter and race-pace segments, where heart rate lags too much. Put the HR ceiling in the description.
- Heart rate lags 60 to 90 s at the start of each rep; say so in the description of sub-threshold sessions.

**Swim**
- Steps by distance (`distanceMeters`, a whole number of metres). For a **yards** pool, distanceMeters = yards x 0.9144 rounded to the **nearest** metre, never truncated: 25 yd = 23, 50 = 46, 100 = 91, 200 = 183, 300 = 274, 400 = 366, 500 = 457. Truncating 365.76 to 365 shows as 399 yd on the watch.
- Pace bands as `targetPaceSecPerKm`: seconds per 100 yd / 0.09144, or seconds per 100 m x 10. `scripts/zones.py --css ... --pool yd` prints every band already converted.
- Put the paces per 100 (yd or m) in the description too. TrainingPeaks shows yard steps as odd metre decimals ("91.0 m") unless the athlete ticks "yds" in the workout view or switches their account to English units; the watch counts yard lengths correctly once the pool is set to 25 yd.
- Swim drill reps need `swimStroke: "drill"` and a `label`.

**Strength and rehab**
- TrainingPeaks can't send strength sessions to a watch. Create the TrainingPeaks entry (it lands as description only, which is expected) and push the same routine to the watch with `push_workout_to_watch` (sport "Strength", one `kind: "strength"` block per exercise with `exerciseCategory`, `sets`, `reps`, `perSide`, `restSec`).
- The watch shows its own time estimate for strength sessions (often longer than real); the athlete moves on with the lap button.

**Bricks and multisport**
- On Garmin, a brick can go as one multisport workout (sport "Brick", steps with `discipline`). In TrainingPeaks, write the ride and the run as two sessions on the same day.

## Example: sub-threshold run by heart rate (TrainingPeaks)

```json
{"date":"2027-01-05","sport":"Run","title":"Sub-threshold 5 x 6 min",
 "description":"About 11 km. 5 x 6 min at 149-161 bpm (roughly 4:40-4:55/km), 1 min easy jog between. HR lags 60-90 s at the start of each rep: settle in, don't chase it. Only if the calf was pain-free on yesterday's run and this morning; otherwise 45 min easy at 135-147 bpm.",
 "workout_blocks":{"blocks":[
  {"kind":"warmup","durationSec":900,"targetHrBpm":[125,145]},
  {"kind":"interval","repeats":5,"work":{"kind":"steady","durationSec":360,"targetHrBpm":[149,161]},"rest":{"kind":"rest","durationSec":60}},
  {"kind":"cooldown","durationSec":600,"targetHrBpm":[125,145]}]}}
```

## Example: CSS swim in a 25 yd pool (CSS 1:33/100 yd)

```json
{"date":"2027-01-08","sport":"Swim","title":"CSS 16 x 100 yd",
 "description":"2,000 yd. 200 easy (1:45-1:54/100 yd), 16 x 100 at 1:31-1:35/100 yd on 15 s rest, 200 easy. Set the pool to 25 yd on the watch.",
 "workout_blocks":{"blocks":[
  {"kind":"warmup","distanceMeters":183,"targetPaceSecPerKm":[1148,1247]},
  {"kind":"interval","repeats":16,"work":{"kind":"steady","distanceMeters":91,"swimStroke":"freestyle","targetPaceSecPerKm":[995,1039]},"rest":{"kind":"rest","durationSec":15}},
  {"kind":"cooldown","distanceMeters":183,"targetPaceSecPerKm":[1148,1247]}]}}
```

## Example: daily rehab pushed to Garmin

```json
{"date":"2027-01-04","provider":"garmin","sport":"Strength","title":"Calf + shin rehab 15 min",
 "description":"3 sets each leg, 30 s rest, slow (3 s up, 3 s down), pain at most 3/10.",
 "workout_blocks":{"blocks":[
  {"kind":"strength","exerciseCategory":"CALF_RAISE","exerciseName":"Bent-knee calf raise","sets":3,"reps":12,"perSide":true,"restSec":30},
  {"kind":"strength","exerciseCategory":"HIP_RAISE","exerciseName":"Single-leg glute bridge","sets":3,"reps":10,"perSide":true,"restSec":30}]}}
```

(Use the athlete's own routine; these exercises are only an example.)
