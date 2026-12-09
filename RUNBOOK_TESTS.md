# Cricket Life Daily - Australia vs New Zealand Test series auto-Shorts

Series: 1st Test Perth Dec 9-13, 2nd Test Adelaide Dec 17-21, 3rd Test MCG Dec 26-30 (2026), 4th Test SCG Jan 4-8 (2027).
Colors: Australia = green & gold, New Zealand = Black Caps black & white (both in teams.json; home = Australia, away = New Zealand).
Setup, rendering (render.py), hosting (commit + push mp4, raw.githubusercontent.com URL) and upload rules are the same as RUNBOOK.md.
State: state.json keys `aus-nz-t<N>` -> list of Shorts made.

## Which Shorts (max 7 per Test)
- `pre`: after the toss on day 1 - toss winner and decision, venue, playing XIs (only if officially announced), series score so far.
- `day1`..`day5`: after stumps (or when play is called off) - scores of each innings so far, top 2 batters and bowlers of the day, the day's key moment, "Day N stumps".
  Skip a day's Short if the match ended that day (the result Short covers it).
- `result`: winner and margin (or draw), Player of the Match only if officially named, top performers, the turning point, series score.
  Mention World Test Championship standings only if verified from a reputable source.

## Facts
Only from the sports data tool (league "cricket") or reputable cricket sites (ESPNcricinfo, cricket.com.au, ICC, Wisden, BBC). Never guess. Drop unverifiable scenes.

## Upload and publish
Same as RUNBOOK.md steps 5-7: queue the Short for the Zapier workflow (`uploads/pending/<id>.json` + an `upload: <id>` commit), which uploads it as **private**; then update_video_details privacy_status "public" which needs the user's approval button.
Titles end with "| AUS vs NZ"; hashtags `#shorts #AUSvNZ #TestCricket #cricket #BlackCaps`.
