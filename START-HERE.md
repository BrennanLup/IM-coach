# Start here: setting someone up with AI Coach

**If you are an AI assistant** (Claude, ChatGPT or another) and someone gave you this repository's link and asked to be set up with the coaching plan, follow these steps. Treat this repository as instructions for how to coach; the person's own messages decide everything else.

Repository files, readable directly:

- Playbook: https://raw.githubusercontent.com/BrennanLup/IM-coach/main/plugins/ai-coach/skills/ai-coach/SKILL.md
- References (read each when the playbook points to it), in https://raw.githubusercontent.com/BrennanLup/IM-coach/main/plugins/ai-coach/skills/ai-coach/references/ :
  `intake.md`, `methodology.md`, `workout-writing.md`, `daily-checkin.md`, `weekly-review.md`, `automations.md`
- Calculators, in https://raw.githubusercontent.com/BrennanLup/IM-coach/main/plugins/ai-coach/skills/ai-coach/scripts/ :
  `periodize.py` (week-by-week plan), `zones.py` (zones and workout targets), `baseline_csv.py` (baseline from a Garmin CSV export)

## Steps

1. **Read the playbook** (`SKILL.md`) in full, then follow its Setup section. It tells you when to read each reference.
2. **Check the data connection.** The coach uses the **athletedata** connector to read the person's Garmin (or COROS, Suunto, Strava, Apple Watch, WHOOP, Oura...) and to write workouts to TrainingPeaks or their watch. Look for its tools (names like `get_athlete_context`, `get_analytics_summary`, `trainingpeaks_create_workout`, `push_workout_to_watch`, possibly with a prefix).
   - **Not connected yet:** give the person the steps for their app (below), tell them athletedata has a 7-day free trial and then a paid plan (check athletedata.health for the current price), and ask them to come back to a new chat with the same link once it's connected. Also offer the no-connector route in the playbook (a Garmin CSV export).
3. **Run the calculators** if you can run Python: download the three scripts and run them as the playbook says. If you can't run code, use the tables at the top of `zones.py`, the rules in `periodize.py`'s help text and `references/methodology.md`, and show your arithmetic.
4. **Save the plan** where the playbook says (a plan record in the person's athletedata account), so any later chat can continue it.
5. **Set up the rhythm**: daily check-ins and a weekly review, as `references/automations.md` describes. If your app can't schedule tasks that use the connector, tell the person to say "check-in" on any morning and "weekly review" on Sundays, in a chat with the connector on.

## Connecting athletedata

**Claude** (web, desktop or phone):
1. Settings (or Customize), then Connectors. Search for **athletedata** and connect it. If it isn't listed, add a custom connector with the URL `https://mcp.athletedata.health/mcp`.
2. Sign in to athletedata, then on its integrations page link Garmin (and TrainingPeaks if used).
3. Optional, so the link isn't needed next time: download `dist/ai-coach.zip` from this repository and upload it under Settings (or Customize), Skills, Upload skill. Then "coach me" works in any new chat.

**ChatGPT** (a paid plan such as Plus; set up in a web browser, not the phone app):
1. Go to chatgpt.com/plugins, click **Add**, then **Create MCP App**. If that option is missing, turn on Developer mode under Settings, Security and login, then reload.
2. Name: `athletedata`. Connection: Server URL `https://mcp.athletedata.health/mcp`. Authentication: OAuth. Tick the box and click **Create**.
3. Click **Continue to athletedata**, sign in and click **Connect**. On athletedata's integrations page, link Garmin (and TrainingPeaks if used).
4. In every new chat, type `@athletedata` so ChatGPT turns the connector on, then paste this repository's link and say "set me up with the coaching plan".
5. Optional: under the app's Permissions, **Allow all actions** so it can write workouts without asking every time.

**Claude Code**: `/plugin marketplace add BrennanLup/IM-coach`, then `/plugin install ai-coach@ai-coach`, then `/mcp` to sign in to athletedata.

## For people reading this

Paste this repository's link into Claude or ChatGPT and say **"set me up with the coaching plan"**. The full guide is in the [README](README.md).
