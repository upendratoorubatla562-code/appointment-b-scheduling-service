# Phase 4 — Verification record

## Assistant-run verification

The assistant ran the documented test command from `D:\Project` on 2026-12-02 using Python 3.13.17:

```powershell
python -m unittest -v
```

Result after adding the supplemental tests: **15 tests passed**. The two lock-sensitive concurrency tests were also run 30 consecutive times; all runs passed. This records assistant-run verification.

## Candidate-provided verification

The candidate subsequently ran these commands in PowerShell from `D:\Project` and pasted the terminal transcript into the conversation:

```powershell
python --version
python -m unittest -v
```

The pasted output reports Python 3.13.17 and **15 tests passed**, ending in `OK`. This is candidate-provided evidence; the assistant did not capture the candidate's terminal directly.

## Acceptance coverage

- Valid booking and UTC-aware stored time: covered.
- Same-provider overlap rejected, with overlap shapes tested on both sides of an existing interval and storage unchanged on rejection: covered.
- Exact adjacency before and after an existing appointment; separate providers: covered.
- Cancellation releases the slot; missing and repeated cancellation have distinct results: covered.
- Invalid timestamp forms, non-positive duration, and blank/`None` identifiers are rejected; invalid booking inputs leave storage unchanged: covered.
- Concurrent bookings for one slot allow exactly one success; concurrent cancellations return one `cancelled` and the rest `already_cancelled`: covered by lock-sensitive tests using a test-only slow dictionary.
- Service, design specification, AI use record, setup instructions, assumptions, invariant, and limitations are present.

## Verification limits

The supplemental concurrency tests deliberately pause reads using `time.sleep` and replace the private `_appointments` mapping. They are stronger than the original start-barrier test for exposing lock-removal races, but remain timing-based and coupled to that private field. They only exercise threads sharing one service instance. No acceptance gap was found in this verification pass. The implementation remains in-memory and does not coordinate processes or machines.
