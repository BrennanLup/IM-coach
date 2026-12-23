# AI Coach (Claude Code plugin)

An AI endurance coach for triathlon, running and cycling. It reads your last 3 months of training data to set a baseline, asks about your goal race, target time and weekly hours, builds a periodized plan to race day and writes the workouts to TrainingPeaks or straight to your watch. Every day it adjusts the plan from what you tell it, and every week it reviews the whole plan.

Setup: install the plugin, run `/mcp`, choose **athletedata** and sign in, then link Garmin (and TrainingPeaks if you use it) on athletedata's integrations page. Then say "coach me" or run `/ai-coach:coach`. Daily: `/ai-coach:checkin how I feel`. Weekly: `/ai-coach:weekly-review`.

Privacy: the plugin stores nothing itself. Training data is read from and written to your own athletedata account and devices; see athletedata's privacy policy at https://www.athletedata.health/privacy. Not medical advice.
