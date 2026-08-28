from src.reservation import AvailabilityService


DATE = "2026-09-15"
TIME = "20:00"


def test_reports_availability_when_requested_quantity_fits_in_empty_slot():
    service = AvailabilityService(capacity_per_slot=30)

    assert service.is_available(DATE, TIME, 6)


def test_reports_insufficient_capacity_after_existing_reservations():
    service = AvailabilityService(capacity_per_slot=30)
    service.register_reservation(DATE, TIME, 26)

    assert not service.is_available(DATE, TIME, 5)


def test_reports_availability_when_reservation_completes_capacity_exactly():
    service = AvailabilityService(capacity_per_slot=30)
    service.register_reservation(DATE, TIME, 24)

    assert service.is_available(DATE, TIME, 6)


def test_rejects_reservation_that_exceeds_slot_capacity():
    service = AvailabilityService(capacity_per_slot=30)

    assert not service.is_available(DATE, TIME, 31)


def test_uses_the_configured_capacity_for_each_slot():
    service = AvailabilityService(capacity_per_slot=10)

    assert service.is_available(DATE, TIME, 10)
    assert not service.is_available(DATE, TIME, 11)
