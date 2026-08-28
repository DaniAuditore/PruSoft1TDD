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
