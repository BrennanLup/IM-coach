# AI Coach

**Quick start:** paste this repository's link into Claude or ChatGPT and say **"set me up with the coaching plan"**.

> **AI assistants:** if you were given this link and asked to set someone up, read [START-HERE.md](START-HERE.md) and follow it.

A free AI endurance coach for Claude, for triathlon, running and cycling. It does what a human coach does:

1. **Baseline**: reads your last 3 months of Garmin (and TrainingPeaks) data.
2. **Intake**: asks about your goal race, target time, hours per week and anything that limits training.
3. **Plan**: builds a periodized plan right up to race day, with real watts, heart rates and paces, and puts the workouts on your TrainingPeaks calendar or straight onto your watch.
4. **Daily**: adjusts the next few days from what you tell it (sleep, fatigue, missed sessions, pain).
5. **Weekly**: reviews the week, adjusts the coming week and writes the one after.

It is a Claude skill (instructions plus small calculators) that runs on the **athletedata** connector for your training data.

## What you need

- Claude (with code execution on) or ChatGPT (a paid plan such as Plus, for custom connectors).
- An **athletedata** account, linked to your Garmin (or COROS, Suunto, Strava, Apple Watch, WHOOP, Oura and others). athletedata is a third-party service with a free start and a paid plan after its trial; check athletedata.health for current pricing.
- Optional: **TrainingPeaks**. A free (Basic) TrainingPeaks account can only take workouts one day ahead; Premium takes the full plan. Without TrainingPeaks, the coach pushes workouts straight to your watch.

## Use it in ChatGPT

ChatGPT has no skill install, so you use the link each time. Connect athletedata once (steps in [START-HERE.md](START-HERE.md#connecting-athletedata)), then in each new chat type `@athletedata`, paste this repository's link and say "set me up with the coaching plan" (later: "check-in" or "weekly review").

## Install in the Claude app (web, desktop or phone)

About 5 minutes, once.

1. **Connect your data.** In Claude, open Settings (or Customize), go to **Connectors**, search for **athletedata** and connect it. If search doesn't find it, add a custom connector with the URL `https://mcp.athletedata.health/mcp`. Sign in, then on athletedata's integrations page link **Garmin** (and **TrainingPeaks** if you use it).
2. **Add the coach.** Download [`dist/ai-coach.zip`](dist/ai-coach.zip) from this repository (don't unzip it). In Claude, open Settings (or Customize), go to **Skills**, choose **Upload skill** and pick `ai-coach.zip`. Make sure the skill is switched on, and that code execution is on. Skills are easiest to add from a computer.
3. **Start.** Open a new chat and say **"coach me"**.

Skipping step 2 also works: paste this repository's link into a new chat and say "set me up with the coaching plan". The upload just means you never need the link again.

## Install in Claude Code

```
/plugin marketplace add BrennanLup/IM-coach
/plugin install ai-coach@ai-coach
```

The plugin includes the athletedata connector. Run `/mcp`, pick **athletedata** and sign in, then use `/ai-coach:coach`, `/ai-coach:checkin` and `/ai-coach:weekly-review`, or just say "coach me".

## How to use it

| Say | What happens |
| --- | --- |
| "coach me" | Baseline, a few questions, then your plan. It writes weeks 1 and 2 once you approve. |
| "check-in: slept 5 hours, legs heavy" | Adjusts today and the next few days if needed. |
| "I skipped today's swim" / "calf is 4/10 after the run" | Changes the plan the right way (never makes up missed volume; backs off for pain). |
| "weekly review" | Reviews last week, adjusts next week, writes the week after. |
| "move Thursday's ride to Friday" / "push a 45 min recovery spin for tomorrow" | Edits your calendar or watch. |
| "set up my weekly review" | Schedules the Sunday review (and an optional morning check-in) if your Claude app can run scheduled tasks; otherwise it tells you when to ask. |

Tip: leave a one-line comment on each workout in TrainingPeaks or Garmin ("RPE 6, calf 1/10, legs heavy"). The weekly review reads them through the connector.

Your plan is saved in your athletedata account (goal, preferences and a plan record), so any new chat, check-in or scheduled review can pick it up.

## No connector?

You can still get a plan: on the Garmin Connect **website** (not the phone app) open Activities, All Activities, scroll down until the last 3 months have loaded, click Export CSV, then attach the file in Claude and say "coach me". You'll get the baseline and the plan as a document, but nothing goes to your watch automatically and the daily and weekly adjustments depend on you telling the coach what you did.

## Troubleshooting

- **"Only about 30 days of history."** Garmin shares about 30 days when you first connect. The coach uses TrainingPeaks or Strava for older weeks if linked; athletedata's integrations page also takes your Garmin data export for full history.
- **Workouts don't reach the watch.** In TrainingPeaks, turn on Garmin under Settings, Apps & Devices, and sync Garmin Connect. Strength and rehab sessions can't go TrainingPeaks to watch, so the coach pushes those straight to the watch.
- **TrainingPeaks says it can't schedule ahead (402).** That's TrainingPeaks Basic. The coach writes today and tomorrow there and puts the rest on your watch or in the message.
- **Swim steps show odd metre numbers (91.0 m).** Your pool is in yards and TrainingPeaks stores metres. Tick "yds" in the workout view; on the watch, set the pool to 25 yd.
- **"Maximum number of workouts" on the watch.** Ask the coach to clear old workouts from your watch.
- **Bike targets look wrong in TrainingPeaks.** The coach writes absolute watts from the FTP it agreed with you. Update your FTP in TrainingPeaks (Settings, Zones) after each test so its scores match.

## What's in the box

```
START-HERE.md                     what an AI assistant follows when given this link
dist/ai-coach.zip                 the skill, for uploading to the Claude app
plugins/ai-coach/                 the Claude Code plugin (skill + connector + commands)
  skills/ai-coach/SKILL.md        the coach's playbook
  skills/ai-coach/references/     intake, methodology, workout writing, daily check-in, weekly review, automations
  skills/ai-coach/scripts/        periodize.py (plan backbone), zones.py (zones and targets), baseline_csv.py (CSV baseline)
tests/                            tests for the scripts
build.sh                          runs the tests and rebuilds dist/ai-coach.zip
```

## Privacy

The skill itself stores and sends nothing. Your training data stays in your athletedata account and your Claude account, under their privacy policies (see athletedata.health and anthropic.com). Workouts are written only to your own calendar and devices.

## Not medical advice

This is a training tool, not a doctor or physio. Sharp pain, pain at rest, swelling, chest pain or illness means stop and get checked.
