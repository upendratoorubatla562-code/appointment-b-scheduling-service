from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from threading import RLock


class BookingError(ValueError):
    """Raised when a booking request is invalid or conflicts with an active booking."""


@dataclass(frozen=True)
class Appointment:
    appointment_id: str
    provider_id: str
    start: datetime
    end: datetime
    cancelled: bool = False


def _identifier(value: str, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise BookingError(f"{field} is required")
    return value.strip()


def _utc_timestamp(value: str, field: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise BookingError(f"{field} must be an ISO 8601 UTC timestamp")
    normalized = value.strip()
    if normalized.endswith("-00:00"):
        raise BookingError(f"{field} must include a known UTC timezone (Z or +00:00)")
    try:
        parsed = datetime.fromisoformat(normalized.replace("Z", "+00:00"))
    except ValueError as exc:
        raise BookingError(f"{field} is not a valid ISO 8601 timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() != timezone.utc.utcoffset(parsed):
        raise BookingError(f"{field} must include a UTC timezone (Z or +00:00)")
    return parsed.astimezone(timezone.utc)


class BookingService:
    """Thread-safe, in-memory booking and cancellation service."""

    def __init__(self) -> None:
        self._appointments: dict[str, Appointment] = {}
        self._lock = RLock()

    def book(self, appointment_id: str, provider_id: str, start: str, end: str) -> Appointment:
        appointment_id = _identifier(appointment_id, "appointment_id")
        provider_id = _identifier(provider_id, "provider_id")
        start_at = _utc_timestamp(start, "start")
        end_at = _utc_timestamp(end, "end")
        if end_at <= start_at:
            raise BookingError("end must be later than start")

        with self._lock:
            if appointment_id in self._appointments:
                raise BookingError("appointment_id already exists")
            for existing in self._appointments.values():
                if existing.cancelled or existing.provider_id != provider_id:
                    continue
                if existing.start < end_at and start_at < existing.end:
                    raise BookingError("appointment conflicts with an active booking")
            appointment = Appointment(appointment_id, provider_id, start_at, end_at)
            self._appointments[appointment_id] = appointment
            return appointment

    def cancel(self, appointment_id: str) -> str:
        appointment_id = _identifier(appointment_id, "appointment_id")
        with self._lock:
            existing = self._appointments.get(appointment_id)
            if existing is None:
                return "not_found"
            if existing.cancelled:
                return "already_cancelled"
            self._appointments[appointment_id] = Appointment(
                existing.appointment_id, existing.provider_id, existing.start, existing.end, True
            )
            return "cancelled"

    def get(self, appointment_id: str) -> Appointment | None:
        appointment_id = _identifier(appointment_id, "appointment_id")
        with self._lock:
            return self._appointments.get(appointment_id)

    def list_appointments(self) -> tuple[Appointment, ...]:
        with self._lock:
            return tuple(self._appointments.values())
