# AI Coach

Your personal AI endurance coach for triathlon, running and cycling.

> **AI assistants:** if you were given this link and asked to set someone up, read [START-HERE.md](START-HERE.md) first and follow it. Its first section, verifying data access, is mandatory.

## Before you start

You need to connect **athletedata** to your AI assistant before the coach can access your training history or manage your workouts.

There are two parts to the setup:

- **athletedata** connects your Garmin, TrainingPeaks and other training platforms.
- **AI Coach** (this repository) provides the coaching methodology, training plans and daily adjustments.

You need both for the full experience.

## Step 1: Connect your training data

1. Create an account at athletedata.health.
2. Open **Integrations**.
3. Connect **Garmin**, and **TrainingPeaks** if you use it. (COROS, Suunto, Strava, Apple Watch, WHOOP, Oura and others work too.)
4. Confirm your activities are syncing.

athletedata offers a seven-day free trial, followed by a paid subscription.

## Step 2: Connect your AI assistant

### ChatGPT

You need a paid ChatGPT plan (Plus or above). Complete this setup in a desktop web browser.

1. Go to chatgpt.com/plugins.
2. Click **Add**, then **Create MCP App**.
3. If that option is missing, turn on **Developer mode** in Settings (Security and login) and reload.
4. Enter these details:

   | Setting | Value |
   | --- | --- |
   | Name | `athletedata` |
   | Server URL | `https://mcp.athletedata.health/mcp` |
   | Authentication | OAuth |

5. Tick the acknowledgement box and click **Create**.
6. Sign in to athletedata and authorize the connection.
7. Start a new chat and **select athletedata from the app picker**.

**Important:** typing `@athletedata` as plain text does not guarantee that the app is active. Make sure you've selected the connected app in the chat.

Optional: in the app's **Permissions**, choose **Allow all actions** so the coach can put workouts on your calendar without asking each time.

### Claude

1. Open **Settings** (or **Customize**), then **Connectors**.
2. Search for **athletedata**.
3. If it isn't listed, add a custom connector with `https://mcp.athletedata.health/mcp`.
4. Sign in and authorize the connection.

### Claude Code

```
/plugin marketplace add BrennanLup/IM-coach
/plugin install ai-coach@ai-coach
```

The plugin includes the athletedata connector. Run `/mcp`, pick **athletedata** and sign in.

## Step 3: Verify your connection

Before starting the coach, send this message in a chat with athletedata turned on:

```
@athletedata
Check my connection status and show me my last three completed workouts. Don't change anything.
```

If you see your actual workouts, you're ready.

If the assistant can't access your activities, check that the connector is turned on in the current conversation and that your training platforms are linked in athletedata. **Don't go on until this works.**

The coach also runs this check by itself every time you start it (in Claude Code: `/ai-coach:verify`), and it stops and tells you exactly what's missing rather than guessing your training history.

## Step 4: Start coaching

Copy and paste this into the same connected conversation:

```
@athletedata
https://github.com/BrennanLup/IM-coach
Set me up with the coaching plan.
```

Your coach walks you through five steps:

1. **Baseline**: analyzes your last 12 weeks of training.
2. **Intake**: understands your goals, availability and limitations.
3. **Training plan**: builds your personalized plan through race day, with real watts, heart rates and paces, and puts the workouts on your TrainingPeaks calendar or straight onto your watch.
4. **Daily check-ins**: adjusts training based on recovery and feedback.
5. **Weekly reviews**: reviews progress and updates upcoming workouts.

**In Claude, skip the link next time:** download [`dist/ai-coach.zip`](dist/ai-coach.zip) (don't unzip it), then in Settings (or Customize), Skills, choose **Upload skill**. After that, "coach me" works in any new chat. ChatGPT has no skill install, so there you paste the link each time.

TrainingPeaks note: a free (Basic) TrainingPeaks account can only take workouts one day ahead; Premium takes the full plan. Without TrainingPeaks, the coach pushes workouts straight to your watch.

## Don't want to connect athletedata?

You can still use AI Coach by uploading a Garmin activities CSV. On the Garmin Connect **website** (not the phone app), open Activities, All Activities, scroll down until the last 3 months have loaded, click **Export CSV**, then attach the file and say "set me up with the coaching plan". You'll receive a written training plan and can give manual updates for check-ins and reviews. Automatic workout syncing and cross-chat plan storage are unavailable.

## How to use it day to day

| Say | What happens |
| --- | --- |
| "check-in: slept 5 hours, legs heavy" | Adjusts today and the next few days if needed. |
| "I skipped today's swim" / "calf is 4/10 after the run" | Changes the plan the right way (never makes up missed volume; backs off for pain). |
| "weekly review" | Reviews last week, adjusts next week, writes the week after. |
| "move Thursday's ride to Friday" / "push a 45 min recovery spin for tomorrow" | Edits your calendar or watch. |
| "set up my weekly review" | Schedules the Sunday review (and an optional morning check-in) if your app can run scheduled tasks; otherwise it tells you when to ask. |

Tip: leave a one-line comment on each workout in TrainingPeaks or Garmin ("RPE 6, calf 1/10, legs heavy"). The weekly review reads them through the connector.

Your plan is saved in your athletedata account (goal, preferences and a plan record), so any new chat, check-in or scheduled review can pick it up.

## Troubleshooting

- **"Only about 30 days of history."** Garmin shares about 30 days when you first connect. The coach uses TrainingPeaks or Strava for older weeks if linked; athletedata's integrations page also takes your Garmin data export for full history.
- **The assistant says it can't see your data.** In ChatGPT, select athletedata from the app picker in that chat (typing it isn't enough). In Claude, check the connector is on for the chat. If you linked a new app in athletedata after adding the connector, remove and re-add the connector so it sees the new tools.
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
