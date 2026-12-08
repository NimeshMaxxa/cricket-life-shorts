# Cricket Life Daily - ILT20 auto-Shorts runbook

Each scheduled run follows these steps.

## Setup
- `npm install` (fonts) and `pip install playwright numpy scipy --break-system-packages` if missing.
- Read `state.json`: map of `<match_id>` -> list of Shorts already made (`pre`, `break`, `result`).

## 1. Find work
Use the sports data tool (league `cricket`) for International League T20 matches today (UTC), or web search.
For each ILT20 match:
- `pre`: toss done (match live or about to start) and `pre` not yet made.
- `break`: first innings complete (second innings started or innings break) and `break` not yet made.
- `result`: match final and `result` not yet made.
If nothing is due, stop quietly (no notification).

### Website source order (user's choice, 8 Dec 2026)
Check CREX (crex.com) first: it is the only site that has worked from these cloud runs. Find the match page with
WebSearch (e.g. `crex <team> vs <team> <match number> ILT20 2026`), then WebFetch that match URL and its scorecard
(the match URL + `/match-scorecard`). Use ESPNcricinfo, Cricbuzz and Google only as fallbacks (ESPNcricinfo refused
fetches, Cricbuzz was blocked, Google refused automated searches). Every fact in a Short must still appear on a page
actually read in this run.

## 2. Facts (only from the data feed or reputable cricket sites; never guess)
- pre: match number, teams, venue, start time, toss winner + decision, playing XIs if available (else omit), current points table (top 6: team, played, points, NRR).
- break: first-innings total and overs, top 2 batters (runs/balls), top 2 bowlers (wkts-runs), target.
- result: winner and margin, Player of the Match (only if a source names it), top performers, the turning point (a key over, partnership or spell taken from the data), updated points table.
If a fact cannot be verified, leave that scene out. Never invent player roles, names or numbers.

## 3. Render
Write `specs/<match_id>-<kind>.json` (format in render.py docstring; 5 scenes, kicker <= 26 chars,
home theme on home-team scenes, away theme on away-team scenes, last scene asks viewers a question),
then `python3 render.py specs/<file>.json videos/<match_id>-<kind>.mp4`. Look at 2 frames before publishing.

## 4. Host
Commit the mp4 + spec + updated state.json and push to `main`.
Public URL: `https://raw.githubusercontent.com/NimeshMaxxa/cricket-life-shorts/main/videos/<file>.mp4`

## 5. Upload (private)
Windsor.ai connector `youtube`, action `upload_video`: video_url above, title (<=100 chars, ends with "| ILT20"),
description with facts + question + `#shorts #ILT20 #cricket` + team hashtags, made_for_kids=false,
privacy_status=**private**, category_id "17" (Sports). Never upload public. Record video id in state.json and push.

## 6. Ask to publish (approval button)
For each Short just uploaded, call Windsor youtube `update_video_details` with video_id and privacy_status "public".
This tool is set to need the user's approval, so the user gets an Allow/Deny button for each Short.
Allowed -> public; record "public" in state.json. Denied or no answer -> leave it private and move on. Never try another way to publish.

## 7. Notify
Push notification: "Cricket Life Daily: N new ILT20 Shorts ready: <titles>. Tap to approve publishing." (plus any failed step).
