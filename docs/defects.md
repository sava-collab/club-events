# Defects
| Issue | What was wrong | How I caught it | Fix commit |
|---|---|---|---|
| Issue 04 Event CRUD | Editing any past event was rejected with "Event date can't be in the past." even when the date wasn't changed, so officers couldn't fix a typo on a past event | Manual browser test: edited only the location of Alumni Networking Social (Nov 7); root cause was a PRD gap, fixed in PRD first ([444fd97](https://github.com/sava-collab/club-events/commit/444fd97)) | [87a45bc](https://github.com/sava-collab/club-events/commit/87a45bc) |

| Issue 04 Event CRUD | Event title over 255 characters crashed the app with a 500 (pymysql DataError 1406: data too long for column 'title'); member form had length checks but event form didn't | Manual edge-case test: pasted a 300+ character title into Add event; saw Traceback in the Flask log | [HASH](https://github.com/sava-collab/club-events/commit/HASH) |