# Provider Appointment Booking Service

A small Python service that books and cancels provider appointments while preventing overlapping active bookings. This project implements the bounded service slice in **AI-Assisted Engineering Assessment: Appointment B**.

## What it does

- Books a valid appointment for a provider.
- Rejects overlapping active appointments for the same provider.
- Allows appointments before or after an existing booking when they do not overlap, including exact adjacency on either side.
- Allows appointments for different providers.
- Releases a time slot after cancellation and reports missing or already-cancelled IDs clearly.
- Rejects invalid timestamps, missing IDs, and non-positive intervals without changing stored bookings.
- Protects the conflict check and insert with a thread lock for callers sharing one service instance.

This is an importable service module. It has no browser interface, web server, or standalone application window; the assessment says a frontend is not required.

## Requirements

- Python **3.10 or newer**
- No third-party packages are required; the service and tests use the Python standard library.

Assistant-run verification used Python 3.13.17 on Windows PowerShell.

## Run a booking example

Open PowerShell and run:

```powershell
cd D:\Project
python -c "from booking_service import BookingService; service = BookingService(); print(service.book('demo-1', 'provider-1', '2030-01-01T10:00:00Z', '2030-01-01T11:00:00Z'))"
```

This creates and prints one sample appointment. The in-memory service exists only for that Python process; the example exits after printing. To use the service from another Python program, import `BookingService` from `booking_service.py`.

## Run the automated tests

From PowerShell, run:

```powershell
cd D:\Project
python --version
python -m unittest -v
```

The 15 tests cover booking success, overlap shapes on both sides, adjacency on both sides, different providers, cancellation, missing and repeat cancellation, invalid input without mutation, reserved appointment IDs, and concurrent booking and cancellation attempts.

## Verification record

The assistant ran the documented test command on 2026-12-02 with Python 3.13.17. Result: **15 tests passed**. The two lock-sensitive concurrency tests also passed 30 consecutive runs.

The candidate later ran `python --version` and `python -m unittest -v` in PowerShell and provided the terminal transcript. It reports Python 3.13.17 and 15 passing tests. The transcript is recorded in `PHASE4_VERIFICATION.md`. Rerun the tests after any later code changes.

## Booking invariant

For any two active appointments belonging to the same provider, their time intervals must not overlap. For existing `[a,b)` and requested `[c,d)` intervals, overlap is `a < d and c < b`. Strict comparisons allow one appointment to end exactly when the next begins. Cancelled appointments are ignored during conflict checks.

## Assumptions

- Timestamps are ISO 8601 and explicitly UTC (`Z` or `+00:00`). Local timestamps, non-zero offsets, and `-00:00` (unknown offset) are rejected.
- Provider and appointment IDs must be non-empty strings after trimming.
- Appointment IDs cannot be reused after cancellation. The cancelled record is kept while the process runs so repeat cancellation can return `already_cancelled` instead of `not_found`.
- Cancellation is permanent; reactivation is not implemented.

## Limitations

Appointments are stored in a process-local dictionary and are lost when the process exits. Each booking scans stored appointments linearly (O(n)); this is suitable for the prototype but would need indexing or a database constraint at larger scale. The lock coordinates threads using one service instance only; it does not coordinate multiple processes or machines. The lock-sensitive tests use a test-only `SlowDict` assigned to the private `_appointments` field and short sleeps to expose race windows; they can require updates if that internal field changes and use timing as a test aid. A production multi-process service would need durable storage and an atomic transaction or constraint for the conflict check and insert.

## Project files

- `booking_service.py` — service and appointment model.
- `test_booking_service.py` — focused core behavior tests.
- `test_booking_service_extra.py` — overlap-shape and lock-sensitive concurrency tests.
- `DESIGN.md` — design specification and tradeoffs.
- `AI_USE.md` — AI prompt/use record and verification evidence.
- `TASK_REFERENCE.md` — full assessment brief used as the source of truth.
- `REQUIREMENTS_CHECKLIST.md` — requirement-to-evidence mapping.

If creating a ZIP for submission, omit the generated `__pycache__` folder.



