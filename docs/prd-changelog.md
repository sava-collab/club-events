# PRD Changelog
Raw agent PRD (unedited): [4dde500](https://github.com/sava-collab/club-events/commit/4dde500)

| PRD section | What I changed | Reason | Commit |
|---|---|---|---|
| 5.1 members | `year` "required text or enum" → `class_year` 4-digit integer 2020–2035; `major` made optional | "Text or enum" was ambiguous and left the agent to guess; a numeric year can be validated; not every member has a declared major | [955e5f0](https://github.com/sava-collab/club-events/commit/955e5f0) |
| 6.2 Events | Reject lowering an event's capacity below its current number of signups | The PRD only checked capacity on new signups, so an officer could shrink an event below its attendee count | [955e5f0](https://github.com/sava-collab/club-events/commit/955e5f0) |
| 6.4 Capacity | Capacity and duplicate checks exclude the signup being edited | Otherwise re-saving any signup on a full event is wrongly rejected as "This event is full." | [955e5f0](https://github.com/sava-collab/club-events/commit/955e5f0) |
| 9. Technical Requirements | "Bootstrap or plain CSS only if it improves usability" → plain HTML + minimal CSS, no Bootstrap or framework | Contradicted the plain-HTML scope decision from the grill session; the loophole let the agent add Bootstrap anyway | [955e5f0](https://github.com/sava-collab/club-events/commit/955e5f0) |
| 6.1 Members | "Reject blank fields / invalid email / duplicate email with a clear error" → exact messages | "Clear error" is untestable; signups had exact messages but members didn't | [a12b2cc](https://github.com/sava-collab/club-events/commit/a12b2cc) |
| 6.2 Events | Blank fields, capacity, and past-date rejections → exact messages | Same reason: consistent, testable validation text | [71b40a4](https://github.com/sava-collab/club-events/commit/71b40a4) |
| 6.2 Events | Past-date check on update only applies when the date is changed | Found in testing: officers couldn't edit any detail of a past event, even fixing a typo in the location | [444fd97](https://github.com/sava-collab/club-events/commit/444fd97) |
