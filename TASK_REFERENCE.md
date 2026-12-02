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
