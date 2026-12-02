"""Additional tests for overlap symmetry and lock-sensitive concurrency.

The concurrency tests replace the private `_appointments` dictionary with a
slow test-only dict so concurrent calls have time to interleave if the service
lock is removed. This is a deliberate test seam; renaming that private field
requires updating these tests.
"""

import threading
import time
import unittest
from concurrent.futures import ThreadPoolExecutor

from booking_service import BookingError, BookingService


class SlowDict(dict):
    """Pause after reads to expose stale-snapshot races in lock mutations."""

    def values(self):
        snapshot = list(super().values())
        time.sleep(0.002)
        return snapshot

    def get(self, key, default=None):
        value = super().get(key, default)
        time.sleep(0.002)
        return value


def slow_service():
    service = BookingService()
    service._appointments = SlowDict()
    return service


def run_together(count, fn):
    """Release count worker threads together and collect their results."""
    barrier = threading.Barrier(count)

    def worker(index):
        barrier.wait(timeout=10)
        return fn(index)

    with ThreadPoolExecutor(max_workers=count) as executor:
        return list(executor.map(worker, range(count)))


class OverlapShapeTests(unittest.TestCase):
    def setUp(self):
        self.service = BookingService()
        self.service.book("a1", "p1", "2030-01-01T10:00:00Z", "2030-01-01T11:00:00Z")

    def book(self, appointment_id, start, end):
        return self.service.book(
            appointment_id, "p1", f"2030-01-01T{start}:00Z", f"2030-01-01T{end}:00Z"
        )

    def test_booking_entirely_before_existing_is_allowed(self):
        self.book("a2", "08:00", "09:00")
        self.assertEqual(len(self.service.list_appointments()), 2)

    def test_adjacent_booking_ending_when_existing_starts_is_allowed(self):
        self.book("a2", "09:00", "10:00")
        self.assertEqual(len(self.service.list_appointments()), 2)

    def test_all_overlap_shapes_are_rejected_without_mutation(self):
        shapes = {
            "identical": ("10:00", "11:00"),
            "starts before, ends inside": ("09:30", "10:30"),
            "starts inside, ends after": ("10:30", "11:30"),
            "inside existing": ("10:15", "10:45"),
            "contains existing": ("09:00", "12:00"),
        }
        for label, (start, end) in shapes.items():
            with self.subTest(label=label):
                with self.assertRaisesRegex(BookingError, "conflicts"):
                    self.book("overlap", start, end)
                self.assertEqual(len(self.service.list_appointments()), 1)


class LockSensitiveConcurrencyTests(unittest.TestCase):
    def test_concurrent_same_slot_bookings_allow_exactly_one(self):
        service = slow_service()

        def attempt(index):
            try:
                service.book(
                    f"a{index}", "p1", "2030-01-01T10:00:00Z", "2030-01-01T11:00:00Z"
                )
                return "booked"
            except BookingError:
                return "rejected"

        outcomes = run_together(16, attempt)
        self.assertEqual(outcomes.count("booked"), 1)
        self.assertEqual(outcomes.count("rejected"), 15)
        self.assertEqual(len(service.list_appointments()), 1)

    def test_concurrent_cancellation_succeeds_once(self):
        service = slow_service()
        service.book("a1", "p1", "2030-01-01T10:00:00Z", "2030-01-01T11:00:00Z")

        outcomes = run_together(16, lambda _: service.cancel("a1"))

        self.assertEqual(outcomes.count("cancelled"), 1)
        self.assertEqual(outcomes.count("already_cancelled"), 15)


if __name__ == "__main__":
    unittest.main()
