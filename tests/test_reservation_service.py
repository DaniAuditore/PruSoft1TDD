from datetime import date, time

import pytest

from src.reservation import ReservationInput, ReservationService


RESERVATION_DATE = date(2026, 9, 1)
OTHER_DATE = date(2026, 9, 2)
DINNER_TIME = time(20, 0)
LUNCH_TIME = time(13, 0)


def reservation_input(
    customer_name="Ada Lovelace",
    quantity=2,
    reservation_date=RESERVATION_DATE,
    reservation_time=DINNER_TIME,
):
    return ReservationInput(
        customer_name=customer_name,
        quantity=quantity,
        reservation_date=reservation_date,
        reservation_time=reservation_time,
    )


def test_create_reservation_with_valid_data():
    service = ReservationService()

    reservation = service.create(reservation_input())

    assert reservation.code == "R-001"
    assert reservation.customer_name == "Ada Lovelace"
    assert reservation.quantity == 2
    assert reservation.reservation_date == RESERVATION_DATE
    assert reservation.reservation_time == DINNER_TIME


@pytest.mark.parametrize(
    "kwargs",
    [
        {"customer_name": None},
        {"customer_name": ""},
        {"quantity": None},
        {"reservation_date": None},
        {"reservation_time": None},
    ],
)
def test_create_rejects_missing_required_data(kwargs):
    with pytest.raises(ValueError):
        ReservationService().create(reservation_input(**kwargs))


@pytest.mark.parametrize("quantity", [0, -1])
def test_create_rejects_non_positive_quantity(quantity):
    with pytest.raises(ValueError, match="greater than zero"):
        ReservationService().create(reservation_input(quantity=quantity))


def test_create_generates_unique_codes():
    service = ReservationService()

    first = service.create(reservation_input(customer_name="Ada", quantity=1))
    second = service.create(reservation_input(customer_name="Grace", quantity=1))

    assert first.code != second.code
    assert [first.code, second.code] == ["R-001", "R-002"]


def test_has_availability_when_slot_is_empty():
    service = ReservationService(capacity_per_slot=30)

    assert service.has_availability(RESERVATION_DATE, DINNER_TIME, quantity=6) is True


def test_create_rejects_when_requested_quantity_exceeds_available_capacity():
    service = ReservationService(capacity_per_slot=5)

    with pytest.raises(ValueError, match="insufficient availability"):
        service.create(reservation_input(quantity=6))


def test_create_allows_reservation_that_exactly_completes_capacity():
    service = ReservationService(capacity_per_slot=6)

    reservation = service.create(reservation_input(quantity=6))

    assert reservation.quantity == 6
    assert service.available_capacity(RESERVATION_DATE, DINNER_TIME) == 0


def test_create_rejects_reservation_that_exceeds_capacity_after_existing_reservations():
    service = ReservationService(capacity_per_slot=30)
    service.create(reservation_input(customer_name="Ada", quantity=26))

    with pytest.raises(ValueError, match="insufficient availability"):
        service.create(reservation_input(customer_name="Grace", quantity=6))


def test_cancel_with_valid_code_marks_reservation_as_cancelled():
    service = ReservationService()
    reservation = service.create(reservation_input())

    cancelled = service.cancel(reservation.code)

    assert cancelled.is_cancelled is True
    assert cancelled.code == reservation.code


def test_cancel_with_nonexistent_code_raises_error():
    service = ReservationService()

    with pytest.raises(ValueError, match="not found"):
        service.cancel("R-999")


def test_cancel_already_cancelled_reservation_raises_error():
    service = ReservationService()
    reservation = service.create(reservation_input())
    service.cancel(reservation.code)

    with pytest.raises(ValueError, match="already cancelled"):
        service.cancel(reservation.code)


def test_cancel_releases_reserved_capacity():
    service = ReservationService(capacity_per_slot=10)
    first = service.create(reservation_input(customer_name="Ada", quantity=6))
    service.create(reservation_input(customer_name="Grace", quantity=4))

    assert service.total_reserved_quantity() == 10
    assert service.available_capacity(RESERVATION_DATE, DINNER_TIME) == 0

    service.cancel(first.code)

    assert service.total_reserved_quantity() == 4
    assert service.available_capacity(RESERVATION_DATE, DINNER_TIME) == 6


def test_capacity_is_available_again_after_cancellation():
    service = ReservationService(capacity_per_slot=10)
    reservation = service.create(reservation_input(quantity=10))

    assert service.has_availability(RESERVATION_DATE, DINNER_TIME, quantity=1) is False

    service.cancel(reservation.code)

    assert service.has_availability(RESERVATION_DATE, DINNER_TIME, quantity=10) is True


def test_list_reservations_by_date_returns_active_reservations_for_that_date():
    service = ReservationService()
    first = service.create(reservation_input(customer_name="Ada", reservation_date=RESERVATION_DATE))
    second = service.create(reservation_input(customer_name="Grace", reservation_date=RESERVATION_DATE))
    service.create(reservation_input(customer_name="Linus", reservation_date=OTHER_DATE))
    third = service.create(
        reservation_input(
            customer_name="Alan",
            reservation_date=RESERVATION_DATE,
            reservation_time=LUNCH_TIME,
        )
    )

    reservations = service.list_by_date(RESERVATION_DATE)

    assert reservations == [first, second, third]


def test_list_reservations_by_date_returns_empty_list_for_date_without_reservations():
    service = ReservationService()
    service.create(reservation_input(reservation_date=RESERVATION_DATE))

    assert service.list_by_date(OTHER_DATE) == []


def test_list_reservations_by_date_excludes_cancelled_reservations_by_default():
    service = ReservationService()
    active = service.create(reservation_input(customer_name="Ada"))
    cancelled = service.create(reservation_input(customer_name="Grace"))

    service.cancel(cancelled.code)

    assert service.list_by_date(RESERVATION_DATE) == [active]
