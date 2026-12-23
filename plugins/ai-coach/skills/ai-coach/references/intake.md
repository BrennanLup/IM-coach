# Intake questions

Send these in **one** message after the baseline, numbered, so the athlete can answer in one reply. Skip any the baseline or saved context already answers, and pre-fill what you can ("Your Garmin FTP says 290 W; is that from a real test?").

1. **The goal.** Which race (name and date), or what goal if it isn't a race? Is it your main race of the season?
2. **The target.** Just finish, a finish time, a PR, a qualifying slot? What was your last result at this distance, with splits if you have them?
3. **Time.** Roughly how many hours a week can you train now, and the most you could do in your biggest weeks? Any weeks you already know are busy (travel, holidays, work)?
4. **Your week.** Which days suit long sessions? Do you want a full rest day, and which day? Can you do two sessions on some days?
5. **Body.** Any pain, injury or recent race you're recovering from? Anything a physio told you to avoid?
6. **Thresholds.** Do you have recent test results: bike FTP (or 20-minute power), run threshold pace or a recent 5k/10k/half time, threshold heart rate, swim CSS or 400 m + 200 m times? If not, the plan starts with tests.
7. **Kit and places.** Power meter on the bike? Indoor trainer? Heart-rate strap? Pool length and whether it's metres or yards? Access to open water before race day?
8. **How you like to train.** By heart rate, pace, power or feel? Any sessions you love or hate?
9. **Where workouts go.** TrainingPeaks (Premium or free?), straight to your Garmin/COROS/Apple Watch, or just a written plan?
10. **Fuel.** Do you want daily eating guidance as well as race fuelling? Any dietary needs?

## What to infer instead of asking

- Starting weekly hours: a judgment call, not a formula. Look at the last 4 and the last 12 complete weeks of swim/bike/run (count weeks with no training as 0; `weekly_volume` leaves them out), their best recent week and their fitness (CTL). If the last month was unusually low for a reason (race recovery, travel, illness) and fitness is still decent, start near the 12-week average. If they ask for more, start at most about 15 to 20% above what they've recently sustained, and say why. When their stated hours and the data disagree, show both and pick the lower for week 1; the ramp gets them to their number.
- Sport mix: from the race type (see `scripts/periodize.py --help`) adjusted toward their weakest leg.
- Rest day: Monday unless they say otherwise.
- Long ride Saturday, long run Sunday, unless they say otherwise.

## Must-haves before building

Race or goal and date, target, hours now and at most, pain or injury, and where workouts go. If one is missing, ask only for that.

## When the goal is very ambitious

Don't refuse and don't promise. Show the time budget leg by leg against their current numbers, say what would have to be true (e.g. "FTP up about 10% and running off the bike at today's threshold pace"), set an A goal and a realistic fallback, and name the test week that will decide which one they race.
