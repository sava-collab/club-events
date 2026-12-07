# Reflection: Building with GitHub Copilot and Spec-Driven Development

## Overview
For this project, I built a club event sign-up app for Collegiate Women in Business using Flask and MySQL. It has three tables: members, events, and signups, which connect the two. I used GitHub Copilot in agent mode and followed the spec-driven workflow: grill session, PRD, issues, then building one issue at a time. Honestly, Copilot was way faster than I expected, but almost every real problem I ran into came from either trusting it too quickly or from gaps in my own spec.

## Where Copilot helped

### The grill made me think before coding
The grill session made me make decisions I usually wouldn't think about until something broke. Copilot asked what should happen if you delete a member who's signed up for events, and I picked RESTRICT so records don't just disappear. It also suggested a composite primary key for signups, and pushing back on that made me think through how editing and deleting signups would actually work before any code existed.
Evidence: [decisions.md](decisions.md), [grill transcript L48](grill-transcript.md?plain=1#L48)

### It built the CRUD fast
Once the PRD and issues were done, Copilot built all three CRUD sections quickly. It even got some tricky stuff right the first time, like letting a member keep the same email when you edit them instead of saying it's already taken. Because I put exact error messages in the issues, the app's messages matched the spec almost everywhere.

### The tests protected my real data
For the tests, Copilot used a separate real MySQL test database with no fake data, and it added a check that refuses to run against `club_events`. After running the tests, I checked my real database myself, and nothing had changed.
Evidence: [fb992bd](https://github.com/sava-collab/club-events/commit/fb992bd)

## Where Copilot misled me

### It added stuff I didn't ask for
Copilot kept sneaking in extra features. The PRD it wrote allowed Bootstrap "if it improves usability," even though I had already decided on plain HTML, and the issues added a JavaScript popup to confirm deletes. Neither one was huge, but they were both things I'd have to explain and didn't need. I only caught them by reading the PRD and issues against my decisions line by line.
Evidence: [prd-changelog.md](prd-changelog.md), [32cfe5b](https://github.com/sava-collab/club-events/commit/32cfe5b)

### It also dropped things I did ask for
The opposite happened too. When Copilot broke the PRD into issues, it left out a few of my rules, like making class year a number and not using row locking. Since Copilot builds from the issues and not the PRD, those rules could have just disappeared from the app if I hadn't checked.
Evidence: [dbc30c3](https://github.com/sava-collab/club-events/commit/dbc30c3), [9df8e48](https://github.com/sava-collab/club-events/commit/9df8e48)

### "Verified" didn't mean it worked
The member form checked field lengths, but the event form didn't, so a 300-character event title crashed the whole app. Copilot said it had verified everything, but it tested with a fake database, so it never hit MySQL's real 255-character limit. I found it by trying weird inputs myself in the browser. After that I stopped taking "verified" at face value.
Evidence: [5ff7e8c](https://github.com/sava-collab/club-events/commit/5ff7e8c)

### Its own test failed for the wrong reason
One of Copilot's tests failed even though the app was working. My first thought was that the tests might be messing with my real data, so I checked the database first, and it was fine. Then I had Copilot figure out the actual cause instead of just deleting the test. It turned out the test was reading old data from a MySQL connection that hadn't refreshed. This was probably my biggest takeaway: a failing test doesn't always mean the app is broken, and a passing one doesn't always mean it's right.
Evidence: [fb992bd](https://github.com/sava-collab/club-events/commit/fb992bd)

### The README didn't match my project
The README Copilot wrote told people to create `.venv`, but my project uses `venv` and `.gitignore` only ignored `venv/`. Someone following the README exactly could accidentally commit thousands of library files. I caught it by comparing the README's commands to my actual files.
Evidence: [0aeb84c](https://github.com/sava-collab/club-events/commit/0aeb84c)

## A bug that was actually my fault
One bug wasn't Copilot's fault at all. My PRD said to reject past dates when creating or updating an event, and Copilot did exactly that. The problem was that officers then couldn't fix even a typo on an event that already happened. I fixed the PRD first and then the code so the spec stayed accurate. This showed me the main risk of spec-driven development: Copilot follows your spec exactly, mistakes included.
Evidence: [444fd97](https://github.com/sava-collab/club-events/commit/444fd97), [87a45bc](https://github.com/sava-collab/club-events/commit/87a45bc)

## What I'd do differently
- Put edge cases in the PRD from the start, like max field lengths and editing old records.
- Test every issue in the browser right after Copilot finishes it, not later.
- Don't trust "verified" when Copilot tested with fake data.
- Set up one terminal tab for the server and one for git from the beginning. I wasted time running commands in the wrong place.

## Conclusion
The best part of spec-driven development was that every mistake was traceable. Since my decisions, PRD, and issues were all written down, I could always compare what Copilot built to what I actually asked for, which is how I caught the extra features, the missing rules, and the README problem. The downside is that Copilot sounds confident even when it's wrong, so testing and judgment are still on me. I'd use this workflow again, but now I see my job as writing clear specs and double-checking everything, not writing every line of code.
