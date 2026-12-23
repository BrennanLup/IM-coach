# Coaching methodology

The rules the plan, the daily check-in and the weekly review all follow. When the athlete asks "why", these are the reasons; explain them in a sentence or two, not a lecture.

## Contents
1. Periodization
2. Load rules
3. Intensity
4. Weekly structure by race type
5. Long-session caps
6. Tests and thresholds
7. Pain and injury rules
8. Fuelling and eating
9. Race targets
10. Plan record

## 1. Periodization

- **Base** (first third or so): mostly easy aerobic volume, technique, strength, tests at the start.
- **Build**: volume keeps rising; add threshold and sweet-spot work, longer long sessions, race-specific bricks.
- **Peak**: highest volume weeks plus race-pace work and 1 to 2 race simulations (a long ride with race-watts segments and a brick run at goal pace). Keep one threshold session a week so the ceiling keeps rising.
- **Recovery weeks**: every 3rd or 4th week at about 60 to 70% of the week before, with retests in some of them.
- **Race week** hours include the race itself; around it, keep 2 to 3 short openers (e.g. 20 to 30 min easy with a few race-pace pickups) and a rest day.
- **Taper**: 1 week for short races, 2 weeks for 70.3 and marathon, 2 to 3 weeks for Ironman. Cut volume (about 60% then 35 to 40% of peak) but keep some short race-pace efforts so the legs stay sharp.
- `scripts/periodize.py` lays this out; you decide the details.

## 2. Load rules

- Raise weekly hours by at most about 10 to 15% a week. A bigger jump is acceptable only from a very low base and only if most of the added time is cycling or swimming.
- Running volume grows slower than total volume: at most about 10% a week, and slower after injury.
- Never add volume to make up for missed sessions. Missed is gone.
- Cut the next week 10 to 20% and keep one hard session per sport when the athlete is clearly tired: start-of-day TSB (`get_pmc_status`) below about -25, HRV clearly down 3 or more days, resting HR up 5 bpm or more for several days, sleep repeatedly poor, easy sessions at unusually high heart rate, or they say they're wrecked.
- Illness: nothing hard until 2 to 3 days symptom-free; no training with fever.

## 3. Intensity

- About 80% of endurance time easy (Zone 1 to 2), the rest at sweet spot/threshold and race pace. Most amateurs ride and run their easy days too hard; fixing that is often the fastest gain.
- Hard days are spread out: e.g. run quality Tuesday, bike quality Thursday, swim quality Friday, long and race-specific at the weekend.
- Sub-threshold ("Norwegian") reps at about 90 to 96% of LTHR give a lot of fitness for modest fatigue. Double-threshold days only when the athlete is running 45+ km a week pain-free and recovering normally.
- Threshold matters even though nobody races a 70.3 at threshold: race pace is a fraction of threshold, so raising threshold raises race pace.

## 4. Weekly structure by race type

Keep the same shape every week so it becomes routine; only the numbers change.

**Triathlon (70.3 / Ironman / Olympic)**
- Mon: rest or easy spin + technique swim
- Tue: run quality (sub-threshold reps) 
- Wed: easy bike + easy/technique swim
- Thu: bike quality (sweet spot 2 x 20 min at 88 to 94% FTP, progressing) + short run off the bike
- Fri: easy bike + swim threshold (e.g. 16 x 100 at CSS on 15 s rest)
- Sat: long ride (race-watts segments in build/peak) + brick run
- Sun: long easy run + long swim
- Daily or 2 to 3 times a week: strength or rehab, 15 to 30 min

**Marathon / half marathon**
- 5 to 6 runs: one quality session (threshold or sub-threshold), one long run (progressing, with marathon-pace segments in build/peak), the rest easy; optional easy cross-training; 2 strength sessions.

**Cycling (gran fondo, time trial, road)**
- 4 to 6 rides: one or two quality sessions (sweet spot/threshold, VO2 in build), a long weekend ride with race-effort segments, the rest easy; 2 strength sessions.

## 5. Long-session caps

| Race | Long ride cap | Long run cap | Weekly run cap (guide) |
| --- | --- | --- | --- |
| Sprint / Olympic | 2.5 to 3 h | 1:30 | 35 to 45 km |
| 70.3 | 4.5 to 5 h (about 140 km) | 1:50 | 50 to 60 km |
| Ironman | 5.5 to 6 h | 2:30 to 2:45 | 60 to 70 km |
| Half marathon | n/a | 1:45 to 2:00 | per athlete |
| Marathon | n/a | 2:45 to 3:00 or 32 to 35 km | per athlete |

Six- to eight-hour rides belong to Ironman training, not 70.3 training.

## 6. Tests and thresholds

Test at the start and in recovery weeks; reset every target from the new numbers.

- **Bike FTP**: 20-minute test x 0.95. From a long, evenly paced ride of about 2.5 to 3 h (e.g. a 90 km hard effort): FTP is about normalized power (from `get_activity_detail` on that ride) / 0.85, but only if it was evenly paced (variability index NP/average power about 1.05 or less; a hilly or surgy ride overstates it) (0.83 if they couldn't have gone harder, 0.88 if it felt comfortably hard). Use whichever estimate is higher. 70.3 race watts are about 95 to 100% of that ride's normalized power if their legs were fine at the end, otherwise 90 to 95%.
- **Run threshold**: 30-minute solo hard run; LTHR = average HR of the last 20 min; threshold pace about that pace.
- **Bike LTHR** (for riding by heart rate): 30-minute solo hard ride, average HR of the last 20 min. Without a test, use the watch's cycling threshold HR if set, or about 5 to 10 bpm below run LTHR, and say it's an estimate. Or from a recent race: 10k pace is about 2 to 3% faster than threshold pace; half marathon pace about 3 to 5% slower.
- **Swim CSS**: (400 time - 200 time) / 2 per 100 (same unit as the pool). From a 1,900 m time trial: CSS per 100 is about TT pace minus 3 s.
- **Stored vs estimated**: if the watch's FTP and the data's estimate disagree by more than 10%, don't silently pick one: write bike targets in absolute watts from your chosen number, tell the athlete which you used, and schedule a test early.
- Tell the athlete to update their thresholds in TrainingPeaks (Settings, Zones) after every test so its scores and %-based targets match.

## 7. Pain and injury rules

- Pain scale 0 to 10 during and the morning after. Any pain (1 to 3/10): that sport stays easy, no intensity. Above 3/10, or worse the next morning: stop that activity and go back one step. Intensity in that sport returns only when it was pain-free during the last session and the morning after.
- The return-to-running gate below decides *whether* they run continuously; the pain scale decides how hard. Any pain on walking or stairs means they're still at the run-walk stage, whatever happened on the last run.
- Return to running after a calf/soleus/Achilles niggle: pass walking and stairs pain-free, 25 single-leg bent-knee heel raises, 20 single-leg hops pain-free; then run-walk (10 x 1 min / 1 min), then 6 x 4 min / 1 min, then 30, 35, 40 min continuous, every other day, flat and easy.
- Keep a short daily rehab or strength routine the athlete chooses; schedule it every day if they want it on their watch.
- Swap a blocked run for an equal-time easy spin, pool run or swim, and say so.
- Red flags (sharp pain, pain at rest, swelling, a pop, numbness, chest pain, fainting): no training, see a professional.

## 8. Fuelling and eating

- **During long sessions and races**: 60 g carbs/hour rising to 80 to 90 g/hour by peak weeks for 70.3 and longer (glucose + fructose mixes). Above 90 g/h is possible with gut training but its performance benefit is unproven; only race what was practised. On the run, 40 to 60 g/h. Fluids and sodium by sweat rate and heat.
- **Day to day**: carbohydrate scales with training (about 5 to 7 g/kg on moderate days, 7 to 10 g/kg on big days), protein about 1.6 to 2.0 g/kg spread over 4 meals, fuel before and after key sessions.
- **Weight**: only if the athlete asks; gradual (about 0.25 to 0.5 kg a week), base phase only, never during peak weeks or taper. If anything suggests disordered eating, drop the numbers and focus on fuelling and health.
- Caffeine (about 3 mg/kg) is the race-day supplement with the strongest evidence; bicarbonate helps short hard efforts more than long steady races and upsets many stomachs.

## 9. Race targets (as % of threshold)

| Race | Bike (% FTP) | Run (% threshold pace speed) | Swim |
| --- | --- | --- | --- |
| Sprint | 88 to 95% | 95 to 100% | at or slightly faster than CSS |
| Olympic | 85 to 92% | 93 to 98% | about CSS |
| 70.3 | 76 to 82% (up to 85% for strong runners) | 87 to 92% | about CSS in a wetsuit |
| Ironman | 65 to 75% | 80 to 85% | CSS + 5 to 8 s/100 |

**Bike split estimate** (flat course, decent aero position, about 75 to 85 kg rider and bike, calm day): speed in km/h is about 35 x (watts / 200)^(1/3). So 200 W is about 35 km/h, 250 W about 37.5, 300 W about 40. A poor position costs 2 to 3 km/h; a lighter rider is faster uphill, not on the flat; hilly 90 km courses add 5 to 15 minutes. Say it's an estimate.

**Run split**: `get_race_prediction` gives an open half-marathon or marathon time; off the bike expect 5 to 8% slower for 70.3 and 10 to 15% for Ironman.

Hilly courses cost several minutes at the same power; hot courses slow the run. Build a time budget from these and **add it up before you show it**.

## 10. Plan record

Save this with `coaching_note_create` (`category: "decision"`, `evidence_type: "athlete_report"`, `evidence_reference`: the athlete's words approving it) after Setup and again whenever it changes, so the weekly review and any future chat can rebuild the plan. The newest record wins. Plain text, one fact per line:

```
AI COACH PLAN RECORD v1
Race: <name>, <date>, <type>. Alternative race: <name, date, or none>. A goal: <time>. Fallback: <time>. Decided at: <test week>.
Later races: <name date> ...
Plan: <start Monday> to <race date>. Weeks: W1 <date> ... with phase and target hours each (from periodize.py).
Weekly structure: Mon ..., Tue ..., ...
Thresholds in use (<date>): FTP <W> (<source>; other sources said <...>), run threshold <pace> /km, run LTHR <bpm>, bike LTHR <bpm>, CSS <pace> per 100 <m|yd>.
Run targets by: <heart rate|pace>. Pool: <25 yd|25 m|50 m>.
Caps: run <km>/week, long ride <h>, long run <h:mm>.
Constraints: <injury, pain rules, rest day, busy weeks>.
Daily routine: <rehab/strength routine with sets and reps, or none>.
Calendar: <TrainingPeaks (Premium|Basic)|Garmin direct|COROS|...>. Written by the coach through: <date>. Athlete's own sessions kept through: <date or none>.
Tests: <dates and what>.
```
