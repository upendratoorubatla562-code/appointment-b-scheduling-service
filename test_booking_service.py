import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from threading import Barrier

from booking_service import BookingError, BookingService


class BookingServiceTests(unittest.TestCase):
    def setUp(self):
        self.service = BookingService()

    def book(self, appointment_id="a1", provider_id="p1", start="2030-01-01T10:00:00Z", end="2030-01-01T11:00:00Z"):
        return self.service.book(appointment_id, provider_id, start, end)

    def test_successful_booking_stores_utc_appointment(self):
        appointment = self.book()
        self.assertEqual(appointment.appointment_id, "a1")
        self.assertEqual(appointment.start, datetime(2030, 1, 1, 10, tzinfo=timezone.utc))
        self.assertEqual(len(self.service.list_appointments()), 1)

    def test_overlapping_booking_for_same_provider_is_rejected(self):
        self.book()
        with self.assertRaisesRegex(BookingError, "conflicts"):
            self.book("a2", start="2030-01-01T10:59:00Z", end="2030-01-01T12:00:00Z")
        self.assertEqual(len(self.service.list_appointments()), 1)

    def test_adjacent_booking_is_allowed(self):
        self.book()
        self.book("a2", start="2030-01-01T11:00:00Z", end="2030-01-01T12:00:00Z")
        self.assertEqual(len(self.service.list_appointments()), 2)

    def test_different_provider_does_not_conflict(self):
        self.book()
        self.book("a2", provider_id="p2")
        self.assertEqual(len(self.service.list_appointments()), 2)

    def test_cancelled_appointment_no_longer_blocks_and_repeat_is_clear(self):
        self.book()
        self.assertEqual(self.service.cancel("a1"), "cancelled")
        self.assertEqual(self.service.cancel("a1"), "already_cancelled")
        self.book("a2")

    def test_cancelled_appointment_id_cannot_be_reused(self):
        self.book()
        self.assertEqual(self.service.cancel("a1"), "cancelled")
        with self.assertRaisesRegex(BookingError, "already exists"):
            self.book("a1", start="2030-01-01T11:00:00Z", end="2030-01-01T12:00:00Z")
        self.assertTrue(self.service.get("a1").cancelled)
        self.assertEqual(len(self.service.list_appointments()), 1)

    def test_cancelling_missing_appointment_is_clear(self):
        self.assertEqual(self.service.cancel("missing"), "not_found")

    def test_invalid_inputs_do_not_change_storage(self):
        invalid_requests = [
            ("", "p", "2030-01-01T10:00:00Z", "2030-01-01T11:00:00Z"),
            ("a", " ", "2030-01-01T10:00:00Z", "2030-01-01T11:00:00Z"),
            (None, "p", "2030-01-01T10:00:00Z", "2030-01-01T11:00:00Z"),
            ("a", None, "2030-01-01T10:00:00Z", "2030-01-01T11:00:00Z"),
            ("a", "p", "not-a-time", "2030-01-01T11:00:00Z"),
            ("a", "p", "2030-01-01T10:00:00", "2030-01-01T11:00:00Z"),
            ("a", "p", "2030-01-01T15:30:00+05:30", "2030-01-01T11:00:00Z"),
            ("a", "p", "2030-01-01T10:00:00-00:00", "2030-01-01T11:00:00Z"),
            ("a", "p", "2030-01-01T10:00:00Z", "2030-01-01T10:00:00Z"),
            ("a", "p", "2030-01-01T11:00:00Z", "2030-01-01T10:00:00Z"),
        ]
        for request in invalid_requests:
            with self.subTest(request=request):
                with self.assertRaises(BookingError):
                    self.service.book(*request)
                self.assertEqual(self.service.list_appointments(), ())

    def test_invalid_cancellation_identifier_is_rejected_without_mutation(self):
        self.book()
        with self.assertRaises(BookingError):
            self.service.cancel(None)
        with self.assertRaises(BookingError):
            self.service.cancel(" ")
        self.assertFalse(self.service.get("a1").cancelled)

    def test_overlapping_concurrent_bookings_allow_only_one(self):
        barrier = Barrier(2)

        def attempt(appointment_id):
            barrier.wait(timeout=3)
            try:
                self.book(appointment_id)
                return "booked"
            except BookingError:
                return "rejected"

        with ThreadPoolExecutor(max_workers=2) as executor:
            outcomes = list(executor.map(attempt, ("a1", "a2")))

        self.assertCountEqual(outcomes, ["booked", "rejected"])
        self.assertEqual(len(self.service.list_appointments()), 1)


if __name__ == "__main__":
    unittest.main()
