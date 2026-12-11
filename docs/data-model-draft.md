# Data model draft (baseline)

## Session
| Field | Type | Notes |
|---|---|---|
| id | int, PK | |
| course | str | e.g. "SQAT" |
| lab_name | str | e.g. "Lab 3" |
| date | date | |
| teacher_token_hash | str | token shown once on creation |
| is_open | bool | default true |
| created_at | datetime | |

## QueueEntry
| Field | Type | Notes |
|---|---|---|
| id | int, PK | |
| session_id | FK -> Session | |
| student_name | str | |
| student_id | str | unique per session |
| status | enum | waiting / presenting / done / skipped |
| joined_at | datetime | defines queue order |
| started_at | datetime, nullable | set when presenting |
| finished_at | datetime, nullable | set when done/skipped |

## Status transitions
waiting -> presenting -> done
waiting -> skipped, presenting -> skipped
waiting -> (deleted) when the student leaves
