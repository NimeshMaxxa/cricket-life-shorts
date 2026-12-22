# Cricket Life - India vs Sri Lanka series (13-27 Dec 2026): hourly Facebook posts + YouTube Shorts

Series (Sri Lanka in India; source myKhel schedule, re-check each match day):
- ODI 1 Visakhapatnam 13 Dec, ODI 2 Bengaluru 16 Dec, ODI 3 Ahmedabad 19 Dec - 2:00 PM IST (08:30 UTC)
- T20I 1 Rajkot 22 Dec, T20I 2 Cuttack 24 Dec, T20I 3 Pune 27 Dec - 7:00 PM IST (13:30 UTC)
Match ids: `slind-odi1..3`, `slind-t20i1..3`. Colors from teams.json: home = India, away = Sri Lanka.
Setup, rendering, hosting and the Zapier upload queue are the same as RUNBOOK.md (steps 1-5).
Always `git pull --rebase` before pushing (the ILT20 and Test tasks push to the same repo).

## CHANGE FROM 22 DEC 2026 (user's choice, 22 Dec 2026) - read this first
Hourly text update posts reached about 10 viewers each, video posts about 200. So from the 22 Dec T20I on:
- Do NOT publish hourly text update posts any more. Step 2 below, and the hourly-post step in the scheduled task's own
  prompt, no longer apply. Skip them.
- Instead, each match gets exactly three Facebook Reels, one per moment, each only once the moment is verified:
  `pre` (after the toss), `break` (innings break), `result` (as step 5).
  For `pre` and `break`, do exactly what step 5 says for `result`: render the Short, push the mp4 to `main` with a normal
  commit (NOT `upload:`), then Windsor `facebook_organic` account `302830786742786` execute_action `create_reel` with
  `{"video_url":"https://raw.githubusercontent.com/NimeshMaxxa/cricket-life-shorts/main/videos/<match_id>-<moment>.mp4","description":<post>}`.
  The description follows step 2's content rules (English + Sinhala, one genuine question in both, 3-5 hashtags incl.
  #INDvSL #CricketLife, original wording, no engagement bait). No separate text post. Log each in `<match_id>.fb_posts`
  and `<match_id>.<moment>.facebook_reel`. If a moment was missed (the next moment has already happened), skip it.
- The same mp4s then go to YouTube via the Zapier queue as step 3 and step 4 say.

## Each hourly run (user's choices, 13 Dec 2026)
1. Find today's India vs Sri Lanka match and its live state (CREX first, then other reputable sites, as in RUNBOOK.md).
   If no match today, or it hasn't reached the toss, or it finished and the result post + result Short are done: stop quietly.
2. Facebook post (AUTO-POST, no approval needed - user's choice 13 Dec 2026): one post per run while the match is on
   (toss / in play / innings break / result). Windsor.ai connector `facebook_organic`, account `302830786742786`
   (Cricket Life), execute_action `create_post` with `{"message": ...}` and NO scheduled_publish_time (publishes now).
   Content: headline with flags (🇮🇳 🇱🇰), current score and overs, key details since the last post (wickets,
   top batters runs/balls, best bowlers, partnerships, required rate), a short Sinhala version AND an English version,
   one genuine discussion question in both languages, 3-5 hashtags (#INDvSL #SLvIND #SriLankaCricket #TeamIndia #CricketLife).
   Monetization rules: 100% original wording, no engagement bait ("like if", "share if", "tag a friend", reaction votes),
   no copied text/photos/footage. Skip the post if nothing changed since the last one (e.g. rain delay with no new info).
   Log each post in state.json under `<match_id>.fb_posts` as {"utc", "post_id", "summary"} so the next run knows what was said.
3. YouTube Shorts (key moments only, max 3 per match): `pre` (after toss), `break` (innings break), `result` - exactly as
   RUNBOOK.md steps 2-5. Titles end with "| IND vs SL"; hashtags `#shorts #INDvSL #SLvIND #cricket #SriLankaCricket`.
4. Publishing (user's choice 13 Dec 2026: publish automatically, no approval): as soon as `uploads/done/<id>.json`
   appears, Zapier YouTube make_api_mutating_request PUT `https://www.googleapis.com/youtube/v3/videos?part=status`
   body `{"id":<video_id>,"status":{"privacyStatus":"public","embeddable":true,"license":"youtube","publicStatsViewable":true,"selfDeclaredMadeForKids":false}}`,
   then GET to confirm and record "public" in state.json.

5. Result Facebook Reel (user's choice, 13 Dec 2026: auto-publish, no approval): once the match result is verified, render
   the `result` Short (RUNBOOK.md steps 2-3), push the mp4 to `main` with a normal commit (NOT `upload:`), then Windsor
   `facebook_organic` account `302830786742786` execute_action `create_reel` with
   `{"video_url":"https://raw.githubusercontent.com/NimeshMaxxa/cricket-life-shorts/main/videos/<match_id>-result.mp4","description":<winning post>}`.
   The description IS that run's result Facebook post (same content rules as step 2: English + Sinhala, question, hashtags),
   so don't also send a separate text result post. Log it in `<match_id>.fb_posts` and `<match_id>.result.facebook_reel`.
   The same mp4 then goes to YouTube via the Zapier queue as usual. One result Reel per match.

## Facts
Every score, name and figure must appear on a page read in this run. Never guess. If a detail can't be verified, leave it
out of the post or drop the scene; if nothing can be verified, skip the post / Short and say so in the notification.

## Notify
Push notification only when something was posted or uploaded, or a step failed: list the Facebook post(s) (one line each)
and the Short title(s) made public. Nothing new -> stay quiet.
