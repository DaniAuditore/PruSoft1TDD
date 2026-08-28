"""Application service for RF01: creating reservations."""

import dataclasses
from dataclasses import dataclass


@dataclass(frozen=True)
class ReservationInput:
    """Data supplied by a caller when requesting a reservation."""

    customer_name: str | None
    quantity: int | None


@dataclass(frozen=True)
class Reservation:
    """A persisted reservation, including its service-generated code."""

    code: str
    customer_name: str
    quantity: int
    is_cancelled: bool = False


class ReservationService:
    """Create reservations with validation and unique in-memory codes."""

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
        )
        self._reservations[code] = reservation
        self._next_code += 1
        return reservation

    def cancel(self, code: str) -> Reservation:
        reservation = self._reservations.get(code)
        if reservation is None:
            raise ValueError(f"reservation {code} not found")
        if reservation.is_cancelled:
            raise ValueError(f"reservation {code} is already cancelled")
        cancelled = dataclasses.replace(reservation, is_cancelled=True)
        self._reservations[code] = cancelled
        return cancelled

    def total_reserved_quantity(self) -> int:
        return sum(
            reservation.quantity
            for reservation in self._reservations.values()
            if not reservation.is_cancelled
        )

    @staticmethod
    def _validate(data: ReservationInput) -> None:
        if not data.customer_name or not data.customer_name.strip():
            raise ValueError("customer_name is required")
        if data.quantity is None:
            raise ValueError("quantity is required")
        if data.quantity <= 0:
            raise ValueError("quantity must be greater than zero")
