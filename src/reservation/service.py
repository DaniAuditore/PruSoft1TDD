"""Application service for reservation creation, cancellation, and queries."""

import dataclasses
from dataclasses import dataclass


@dataclass(frozen=True)
class ReservationInput:
    """Data supplied by a caller when requesting a reservation."""

    customer_name: str | None
    quantity: int | None
    reservation_date: str | None = None


@dataclass(frozen=True)
class Reservation:
    """A persisted reservation, including its service-generated code."""

    code: str
    customer_name: str
    quantity: int
    reservation_date: str | None = None
    is_cancelled: bool = False


class ReservationService:
    """Create, cancel, and query reservations stored in memory."""

    def __init__(self) -> None:
        self._reservations: dict[str, Reservation] = {}
        self._next_code = 1

    def create(self, data: ReservationInput) -> Reservation:
        self._validate(data)
        code = f"R-{self._next_code:03d}"
        reservation = Reservation(
            code=code,
            customer_name=data.customer_name.strip(),
            quantity=data.quantity,
            reservation_date=data.reservation_date,
        )
        self._reservations[code] = reservation
        self._next_code += 1
        return reservation

    def cancel(self, code: str) -> Reservation:
        reservation = self._get_existing(code)
        if reservation.is_cancelled:
            raise ValueError(f"reservation {code} is already cancelled")
        cancelled = dataclasses.replace(reservation, is_cancelled=True)
        self._reservations[code] = cancelled
        return cancelled

    def get_by_date(self, reservation_date: str) -> list[Reservation]:
        return self._active_reservations(reservation_date)

    def total_reserved_quantity(self, reservation_date: str | None = None) -> int:
        return sum(
            reservation.quantity
            for reservation in self._active_reservations(reservation_date)
        )

    def _active_reservations(
        self, reservation_date: str | None = None
    ) -> list[Reservation]:
        return [
            reservation
            for reservation in self._reservations.values()
            if not reservation.is_cancelled
            and (
                reservation_date is None
                or reservation.reservation_date == reservation_date
            )
        ]

    def _get_existing(self, code: str) -> Reservation:
        reservation = self._reservations.get(code)
        if reservation is None:
            raise ValueError(f"reservation {code} not found")
        return reservation

    @staticmethod
    def _validate(data: ReservationInput) -> None:
        if not data.customer_name or not data.customer_name.strip():
            raise ValueError("customer_name is required")
        if data.quantity is None:
            raise ValueError("quantity is required")
        if data.quantity <= 0:
            raise ValueError("quantity must be greater than zero")
