import pytest

from src.reservation import ReservationInput, ReservationService


def test_create_reservation_with_valid_data():
    service = ReservationService()

    reservation = service.create(ReservationInput(customer_name="Ada Lovelace", quantity=2))

    assert reservation.code == "R-001"
    assert reservation.customer_name == "Ada Lovelace"
    assert reservation.quantity == 2


@pytest.mark.parametrize(
    "data",
    [
        ReservationInput(customer_name=None, quantity=1),
        ReservationInput(customer_name="", quantity=1),
        ReservationInput(customer_name="Ada Lovelace", quantity=None),
    ],
)
def test_create_rejects_missing_required_data(data):
    with pytest.raises(ValueError):
        ReservationService().create(data)


@pytest.mark.parametrize("quantity", [0, -1])
def test_create_rejects_non_positive_quantity(quantity):
    with pytest.raises(ValueError, match="greater than zero"):
        ReservationService().create(ReservationInput(customer_name="Ada Lovelace", quantity=quantity))


def test_create_generates_unique_codes():
    service = ReservationService()

    first = service.create(ReservationInput(customer_name="Ada", quantity=1))
    second = service.create(ReservationInput(customer_name="Grace", quantity=1))

    assert first.code != second.code
    assert [first.code, second.code] == ["R-001", "R-002"]


def test_cancel_with_valid_code_marks_reservation_as_cancelled():
    service = ReservationService()
    reservation = service.create(ReservationInput(customer_name="Ada Lovelace", quantity=2))

    cancelled = service.cancel(reservation.code)

    assert cancelled.is_cancelled is True
    assert cancelled.code == reservation.code


def test_cancel_with_nonexistent_code_raises_error():
    service = ReservationService()

    with pytest.raises(ValueError, match="not found"):
        service.cancel("R-999")


def test_cancel_already_cancelled_reservation_raises_error():
    service = ReservationService()
    reservation = service.create(ReservationInput(customer_name="Ada Lovelace", quantity=2))
    service.cancel(reservation.code)

    with pytest.raises(ValueError, match="already cancelled"):
        service.cancel(reservation.code)


def test_cancel_releases_reserved_capacity():
    service = ReservationService()
    first = service.create(ReservationInput(customer_name="Ada", quantity=6))
    service.create(ReservationInput(customer_name="Grace", quantity=4))

    assert service.total_reserved_quantity() == 10

    service.cancel(first.code)

    assert service.total_reserved_quantity() == 4
