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

## 5. Upload (private) - via the Zapier workflow, NOT Windsor
Windsor upload_video is capped at 1 upload/day, so uploads go through the Zapier workflow
"Upload Cricket Life Shorts to YouTube (private)" (https://zapier.com/workflow/01a258de-7a6b-7708-9b9c-01772cb88f31).
It watches new commits on `main` and uploads ONLY when a commit's first line is exactly `upload: <short-id>`.
1. Write `uploads/pending/<short-id>.json`:
   `{"id","video_path":"videos/<short-id>.mp4","title"(<=100 chars),"description","tags":[...],"category_id":"17"}`
   Title ends with "| ILT20" (or "| AUS vs NZ" for the Test series); description = facts + question + hashtags.
2. Commit the mp4, spec and pending json TOGETHER in one commit whose message first line is `upload: <short-id>`, then push.
   (One `upload:` commit per Short. Other commits must never start with `upload:`.)
3. The workflow uploads as **private** and commits `uploads/done/<short-id>.json` (`video_id`, `url`) with message
   `zapier: uploaded <short-id> ...`. Poll with `git pull` every 60 s for up to 20 min for that file.
   Got it -> record video_id + status "uploaded_private" in state.json and push. Not there after 20 min -> report it as a
   failed step; a later run picks it up (any done file whose state isn't public/denied still needs step 6).
Never upload public. Do not upload directly with Windsor or Zapier unless the user asks; that would duplicate the workflow's upload.

## 6. Ask to publish (approval button)
For each Short just uploaded (and any earlier `uploads/done/` Short still not public and not denied), call Windsor youtube `update_video_details` with video_id and privacy_status "public".
This tool is set to need the user's approval, so the user gets an Allow/Deny button for each Short.
Allowed -> public; record "public" in state.json. Denied or no answer -> leave it private and move on. Never try another way to publish.

## 7. Notify
Push notification: "Cricket Life Daily: N new ILT20 Shorts ready: <titles>. Tap to approve publishing." (plus any failed step).
