# Research notes

## Observed problem (baseline)
- Students wait at the classroom door during lab defenses without knowing their order.
- Order is agreed verbally or in a group chat; disputes about "who was first" happen.
- Nobody knows the expected waiting time; people leave and miss their turn.
- The instructor manages the crowd instead of evaluating work.

## Usability walkthrough (MVP feedback)

Date: 2026-12-11 · Method: short survey of groupmates (group SE-2418) in chat, after showing the project idea and API.
Participants: 2 students (names kept private).

Questions asked:
1. Would a platform to take a place in the queue for lab defenses be useful?
2. Would you join the queue by scanning a QR code from your phone?

### Feedback
- Both students said a platform where you can take a place in the queue for a lab defense would be useful — confirms the problem from the Charter.
- Both students agreed that joining by QR code would be convenient.

### Decisions
- Problem statement confirmed → no change to v1 scope.
- QR code for joining a session → deferred to v2 (new issue with `v2` label): it needs a student-facing web page (MVP-9, Should Have) first, so it does not fit the current Must Have scope.

