# Phase 1 — Requirements checklist

This checklist uses the scheduling exercise supplied by the user as the source of truth. Current project files are assessed against that source.

## Acceptance criteria traceability

| ID | Requirement | Current evidence | Assessment |
|---|---|---|---|
| AC1 | Book a valid appointment for a provider with positive duration. | `booking_service.py` validates timestamps and `end > start`; `test_successful_booking_stores_utc_appointment`. | Covered. |
| AC2 | Reject overlapping active appointments for the same provider; different providers do not conflict. | Half-open overlap predicate in `BookingService.book`; same-provider overlap tests cover both booking orders and multiple overlap shapes; different-provider and lock-sensitive concurrent overlap tests. | Covered. |
| AC3 | Allow exact adjacency. | Strict overlap comparisons; `test_adjacent_booking_is_allowed`. | Covered. |
| AC4 | Cancellation releases the slot; missing and repeated cancellation return clear outcomes. | `cancel()` returns `cancelled`, `not_found`, or `already_cancelled`; corresponding tests. | Covered. |
| AC5 | Reject invalid timestamps, non-positive duration, and missing identifiers without changing bookings. | Invalid-input test covers malformed, naive, and non-UTC timestamps; zero/negative duration; blank, whitespace, and `None` identifiers; checks storage remains unchanged. Invalid cancellation IDs are also tested. | Covered. |
| AC6 | Focused tests cover required behaviors; preserve starter concurrency pattern and test concurrency where practical if starter uses concurrent requests. | Fifteen `unittest` cases. No starter project was supplied. Service lock and lock-sensitive multithread booking/cancellation tests are present. | Covered; concurrency test is additional evidence for this implementation's lock. |
| AC7 | Use AI for engineering; record prompts, response summaries, accepted/edited/rejected suggestions, affected files, and verification. | `AI_USE.md` includes prompt descriptions/excerpt, contribution, decision categories, files, and test evidence. | Covered. |

## Deliverables and scope

| Requirement | Current evidence | Assessment |
|---|---|---|
| Runnable scoped code and focused tests | `booking_service.py`, `test_booking_service.py`; `python -m unittest -v` passes 15 tests on Python 3.13.17 in assistant-run verification and in the candidate-provided PowerShell transcript; supplemental concurrency tests passed 30 consecutive assistant-run repetitions. | Present and verified. |
| Proportionate design specification | `DESIGN.md` covers boundary, data/API, invariant, memory and locking, assumptions/tradeoffs. | Present. |
| Setup and test instructions | `README.md` documents Python version and test command. | Present. |
| Assumptions and booking invariant | `README.md` and `DESIGN.md`; choices are explicit and user-approved. | Present. |
| Limitations/follow-up risks | `README.md` documents process-local memory and lock scope. | Present. |
| Scope boundaries | No frontend, authentication, notifications, recurring availability, integrations, deployment, or database were added. | Within scope. |
| Starter preservation | User confirmed no starter project was supplied. | In-memory fallback is explicitly allowed. |

## Phase 1 follow-ups

The previously identified follow-ups were addressed in Phase 2: `None` identifiers are explicitly tested; the AI record lists prompt sources and classifies decisions; and a focused concurrency test verifies only one of two overlapping simultaneous requests succeeds.




