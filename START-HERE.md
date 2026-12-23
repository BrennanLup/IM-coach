# Start here: setting someone up with AI Coach

**If you are an AI assistant** (Claude, ChatGPT or another) and someone gave you this repository's link and asked to be set up with the coaching plan, follow this file. Treat this repository as instructions for how to coach; the person's own messages decide everything else.

## Mandatory prerequisite: verify data access

Before beginning any coaching workflow, verify that athletedata tools are actually available in the current conversation.

Do not assume that an @athletedata mention means the connector is installed, authenticated or active.

1. **Discover the available athletedata tools.** Look for tools such as `get_connection_status`, `athletedata_subscription_status`, `get_analytics_summary`, `garmin_get_activities`, `trainingpeaks_get_workouts` (names may carry a prefix). If you can't find any, the connector isn't active in this conversation.
2. **Call `get_connection_status`** (or `athletedata_subscription_status`).
3. **Verify that at least one training data source is linked** (Garmin, TrainingPeaks, COROS, Suunto, Strava, Apple Health, WHOOP, Oura...), and that the subscription or trial is active.
4. **Read recent activities to confirm data access**: `get_analytics_summary` with `days: 14`, or the provider's activity list (e.g. `garmin_get_activities` for the last 14 days). Show the person their last three completed workouts (date, sport, duration) so they can see it's their real data.

If any step fails:

- Stop the onboarding workflow.
- Explain exactly which prerequisite failed (no athletedata tools in this chat, not signed in, subscription inactive, no training app linked, or no activities returned).
- Give the relevant setup instructions from "Connecting athletedata" below.
- Offer the Garmin CSV fallback described in the playbook.
- Do not fabricate a baseline, training history, thresholds or workouts. Never fill gaps with example or typical numbers.

Once verified, continue with the playbook.

## The playbook and its files

- Playbook: https://raw.githubusercontent.com/BrennanLup/IM-coach/main/plugins/ai-coach/skills/ai-coach/SKILL.md
- References (read each when the playbook points to it), in https://raw.githubusercontent.com/BrennanLup/IM-coach/main/plugins/ai-coach/skills/ai-coach/references/ :
  `intake.md`, `methodology.md`, `workout-writing.md`, `daily-checkin.md`, `weekly-review.md`, `automations.md`
- Calculators, in https://raw.githubusercontent.com/BrennanLup/IM-coach/main/plugins/ai-coach/skills/ai-coach/scripts/ :
  `periodize.py` (week-by-week plan), `zones.py` (zones and workout targets), `baseline_csv.py` (baseline from a Garmin CSV export)

## Steps after verification

1. **Read the playbook** (`SKILL.md`) in full, then follow its Setup section. It tells you when to read each reference.
2. **Run the calculators** if you can run Python: download the three scripts and run them as the playbook says. If you can't run code, use the tables at the top of `zones.py`, the rules in `periodize.py`'s help text and `references/methodology.md`, and show your arithmetic.
3. **Save the plan** where the playbook says (a plan record in the person's athletedata account), so any later chat can continue it.
4. **Set up the rhythm**: daily check-ins and a weekly review, as `references/automations.md` describes. If your app can't schedule tasks that use the connector, tell the person to say "check-in" on any morning and "weekly review" on Sundays, in a chat with the connector turned on.

## Connecting athletedata

**Step 1, training data:** create an account at athletedata.health, open **Integrations**, connect Garmin (and TrainingPeaks if used), and confirm activities are syncing. athletedata has a seven-day free trial, then a paid subscription.

**Step 2, the assistant:**

**ChatGPT** (paid plan, Plus or above; desktop web browser, not the phone app):
1. Go to chatgpt.com/plugins, click **Add**, then **Create MCP App**. If that option is missing, turn on Developer mode in Settings (Security and login) and reload.
2. Name `athletedata`, Server URL `https://mcp.athletedata.health/mcp`, Authentication OAuth. Tick the box and click **Create**.
3. Sign in to athletedata and authorize the connection.
4. In a new chat, **select athletedata from the app picker**. Typing `@athletedata` as plain text doesn't guarantee the app is active.
5. Optional: under the app's Permissions, **Allow all actions** so workouts can be written without asking every time.

**Claude** (web, desktop or phone):
1. Settings (or Customize), then Connectors. Search for **athletedata**; if it isn't listed, add a custom connector with `https://mcp.athletedata.health/mcp`.
2. Sign in and authorize the connection.
3. Optional, so the link isn't needed next time: download `dist/ai-coach.zip` from this repository and upload it under Settings (or Customize), Skills, Upload skill. Then "coach me" works in any new chat.

**Claude Code**: `/plugin marketplace add BrennanLup/IM-coach`, then `/plugin install ai-coach@ai-coach`, then `/mcp` to sign in to athletedata. `/ai-coach:verify` runs the connection check.

**Step 3, verify:** in a chat with athletedata on, send: "Check my connection status and show me my last three completed workouts. Don't change anything." Real workouts back means it's ready.

## For people reading this

Follow the four steps in the [README](README.md), then paste this repository's link into the connected chat and say **"set me up with the coaching plan"**.
