# AI use record — Appointment B assessment

This record distinguishes the user's actual assessment prompt and instructions from AI response summaries. The solution code and tests were drafted with AI assistance, then reviewed against the task and verified.

## Prompts used

### Prompt 1 — Assessment brief supplied by the user (verbatim)

The full prompt text used to guide the engineering work is reproduced below directly, so this record does not depend on a separate reference file:

# AI-Assisted Engineering Assessment: Appointment B

## Objective

Complete one bounded scheduling feature with AI used as an engineering assistant. Demonstrate clear task decomposition, thoughtful review of AI output, and independent verification. This exercise is about building a reliable service slice, not a complete web application.

## Problem Statement

A scheduling service must prevent a provider from being booked for overlapping active appointments. Implement conflict-safe booking and cancellation in the provided starter project. If no starter project is supplied, implement a small service or command-line prototype using an in-memory store; a frontend is not required.

Use UTC timestamps and state any additional assumptions. A cancelled appointment must no longer block its time. When working in a starter project, keep its existing interface and persistence approach.

## Acceptance Criteria

1. A valid appointment can be booked for a provider and a positive-duration time interval.
2. A booking is rejected when it overlaps another active appointment for the same provider. Appointments for different providers do not conflict.
3. Adjacent appointments are allowed when one ends at the exact time the next begins.
4. A cancelled appointment no longer prevents a new booking for that time. Cancelling a missing or already-cancelled booking returns a clear result.
5. Invalid timestamps, non-positive durations, and missing identifiers are rejected without changing stored bookings.
6. Tests cover successful booking, same-provider overlap, adjacency, different providers, cancellation, and invalid input. If the starter uses concurrent requests, preserve its transaction or locking pattern and add a focused concurrency test where practical.
7. Use AI for at least one engineering activity. Record the prompts used, relevant AI response or summary, whether each suggestion was accepted, edited, or rejected, and how the resulting work was verified.

## Scope Boundaries

- Implement only the booking-conflict and cancellation slice; do not build the full scheduling product.
- Do not add a frontend, authentication, notifications, recurring availability, calendar integration, deployment, or a new database unless the starter project requires it.
- Do not implement separate greenfield, brownfield, and ambiguous scenarios. Work in the supplied starter; otherwise use the minimal service or CLI fallback described above.
- Keep time-zone handling to UTC and document that assumption.

## Deliverables

- Runnable code for the scoped feature and focused automated tests.
- A design specification document describing the proposed or implemented service boundary, relevant data/API design, booking invariant, concurrency or persistence approach, and key assumptions or tradeoffs. Keep it proportionate to this bounded feature.
- An AI prompt and use record containing the prompts used for the solution, relevant response excerpts or summaries, how suggestions were accepted, edited, or rejected, and the files or decisions they informed. Include verification evidence for AI-assisted changes.
- Brief setup and run instructions, including the commands used to execute the tests.
- A short note describing assumptions and the booking invariant.
- A concise summary of limitations or follow-up risks discovered within scope.

## Candidate Expectations

- Start by understanding the supplied project and its existing interfaces, persistence, and test conventions. If no starter is supplied, use the minimal service or CLI fallback; do not build a frontend.
- Use UTC for appointment timestamps and state any assumptions that affect behavior.
- Use AI for at least one engineering activity, but independently review and verify any AI-generated suggestion before relying on it. Be candid about what AI contributed and what you changed or rejected.
- Do not include credentials, secrets, or unnecessary sensitive data in prompts or submitted prompt records.
- Prioritize correctness of the booking invariant, focused tests, understandable changes, and evidence of independent review over feature count or extra infrastructure.
- Submit the implementation and all listed deliverables together so the work can be run and reviewed.

## Suggested Timebox

Suggested effort: 7---8 hours. Focus the time on the scoped feature, its tests, the design specification, and a clear record of AI use and verification.


### Prompt 2 — User's initial request for task explanation (verbatim)

> first help me to understand the task do i need to ceate any agent or build the application wat exacty i need to do ?

### Prompt 3 — User's request for a stepwise breakdown (verbatim)

> can we breadown because i am not getting the exact task first what i need to do we will do in step wise [hase

### Implementation authorization and choices

The user confirmed no starter project was supplied, chose Python, selected `D:\Project`, and approved building the service, tests, and documents. The user later approved accepting only explicitly UTC timestamps and keeping appointment IDs reserved after cancellation.

## Relevant AI responses and decisions

- **Accepted:** Use half-open intervals. The overlap predicate is `existing.start < requested.end and requested.start < existing.end`; this rejects true overlaps and permits exact adjacency.
- **Accepted:** Ignore cancelled appointments in conflict checks and return distinct cancellation outcomes.
- **Accepted:** Protect the conflict check and insert with one lock for threads sharing a service instance.
- **Accepted after user review:** Require timestamps marked UTC and keep IDs reserved after cancellation; these choices are documented in `DESIGN.md`.
- **Edited after review feedback supplied by the user:** Added tests for bookings before an existing appointment, left-side adjacency, overlap shapes, and lock-sensitive concurrent booking/cancellation. The tests use a test-only `SlowDict` and short sleeps, so they are coupled to `_appointments` and timing; this limitation is documented.
- **Rejected/deferred:** Did not add the suggested `BookingConflictError` subclass because it is outside the required behavior and would expand the API. Did not add a database, frontend, or authentication because they are out of scope.

## Files and decisions informed

The assessment informed `booking_service.py`, both test files, `README.md`, and `DESIGN.md`. Review feedback informed `test_booking_service_extra.py`, the concurrency test caveat, and the complexity limitation in the design.

## Verification evidence

- **Assistant-run:** On Python 3.13.17, `python -m unittest -v` passed all 15 tests. The two lock-sensitive concurrency tests also passed 30 consecutive assistant-run repetitions.
- **Candidate-provided:** The user pasted terminal output from `D:\Project` showing Python 3.13.17 and `python -m unittest -v` passing all 15 tests (`OK`). The corresponding record is in `PHASE4_VERIFICATION.md`.
