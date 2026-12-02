# Design specification

## Service boundary

`BookingService` is the boundary for creating, cancelling, and reading appointments. It has no HTTP layer or frontend. The in-memory Python dictionary is the repository for this prototype.

## Data and API

An `Appointment` contains `appointment_id`, `provider_id`, UTC `start` and `end` datetimes, and a `cancelled` flag.

- `book(appointment_id, provider_id, start, end)` returns the stored appointment or raises `BookingError` for invalid input, a duplicate identifier, or a provider conflict.
- `cancel(appointment_id)` returns `cancelled`, `not_found`, or `already_cancelled`. A blank or missing identifier raises `BookingError`.
- `get()` and `list_appointments()` provide read access for this small service slice.

## Booking invariant

No two active appointments for the same provider may overlap. For existing interval `[a,b)` and requested interval `[c,d)`, they overlap exactly when `a < d and c < b`. Strict comparisons permit adjacency on either side. Cancelled appointments are omitted from conflict checks.

## Persistence and concurrency

The service uses process-local memory and a reentrant lock. Input validation happens before mutation; duplicate-ID lookup, conflict scan, and insertion happen together under the lock. Cancellation reads and updates under the same lock. The conflict scan is O(n) in the number of stored appointments because it checks the in-memory collection linearly. This is acceptable for the small prototype; a larger service could index by provider or use a persistent store with an atomic constraint. The lock protects concurrent threads sharing one service instance, not separate processes, machines, or service instances.

The core concurrency test starts two threads together, but by itself does not guarantee interleaving inside the check-and-insert critical section. Supplemental lock-sensitive tests use a test-only `SlowDict` to pause reads and expose that race when the lock is removed. Those tests replace the private `_appointments` field and use short sleeps, so they are coupled to this implementation detail and timing; they do not prove cross-process safety.

## Assumptions and tradeoffs

These are explicit implementation choices because the task does not specify them:

- Timestamp inputs must be ISO 8601 and explicitly UTC (`Z` or `+00:00`). Other offsets, timezone-naive values, and `-00:00` (unknown offset) are rejected; accepted values are stored as UTC-aware datetimes.
- Identifiers are non-empty strings after trimming.
- Appointment IDs are never reused, including after cancellation. The cancelled record is retained for the lifetime of the process so a repeated cancellation can return `already_cancelled` rather than `not_found`.
- Cancellation is permanent; reactivation is not part of this slice.
- Intervals are half-open `[start, end)`, as required to permit exact adjacency.
- No durable persistence, API transport, authentication, or timezone conversion is in scope.

## Review decision

The selected design satisfies the supplied scope with a small service boundary. A future multi-process deployment would need a persistent transaction or database constraint that makes conflict detection and insertion atomic across instances.

