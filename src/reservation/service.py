"""Application service for restaurant reservation management."""

import dataclasses
from dataclasses import dataclass
from datetime import date, time


@dataclass(frozen=True)
class ReservationInput:
    """Data supplied by a caller when requesting a reservation."""

    customer_name: str | None
    quantity: int | None
    reservation_date: date | None
    reservation_time: time | None


@dataclass(frozen=True)
class Reservation:
    """A persisted reservation, including its service-generated code."""

    code: str
    customer_name: str
    quantity: int
    reservation_date: date
    reservation_time: time
    is_cancelled: bool = False


class ReservationService:
    """Manage in-memory reservations with per-slot capacity validation."""

    def __init__(self, capacity_per_slot: int = 30) -> None:
        if capacity_per_slot <= 0:
            raise ValueError("capacity_per_slot must be greater than zero")
        self._capacity_per_slot = capacity_per_slot
        self._reservations: dict[str, Reservation] = {}
        self._next_code = 1

    def create(self, data: ReservationInput) -> Reservation:
        self._validate(data)
        if not self.has_availability(
            data.reservation_date,
            data.reservation_time,
            data.quantity,
        ):
            raise ValueError("insufficient availability")
        code = f"R-{self._next_code:03d}"
        reservation = Reservation(
            code=code,
            customer_name=data.customer_name.strip(),
            quantity=data.quantity,
            reservation_date=data.reservation_date,
            reservation_time=data.reservation_time,
        )
        self._reservations[code] = reservation
        self._next_code += 1
        return reservation

    def has_availability(
        self,
        reservation_date: date | None,
        reservation_time: time | None,
        quantity: int | None,
    ) -> bool:
        self._validate_slot(reservation_date, reservation_time)
        self._validate_quantity(quantity)
        return self.available_capacity(reservation_date, reservation_time) >= quantity

    def available_capacity(
        self,
        reservation_date: date | None,
        reservation_time: time | None,
    ) -> int:
        self._validate_slot(reservation_date, reservation_time)
        reserved = self._reserved_quantity_for_slot(reservation_date, reservation_time)
        return self._capacity_per_slot - reserved

    def cancel(self, code: str) -> Reservation:
        reservation = self._get_existing(code)
        if reservation.is_cancelled:
            raise ValueError(f"reservation {code} is already cancelled")
        cancelled = dataclasses.replace(reservation, is_cancelled=True)
        self._reservations[code] = cancelled
        return cancelled

    def total_reserved_quantity(self) -> int:
        return sum(reservation.quantity for reservation in self._active_reservations())

    def list_by_date(self, reservation_date: date | None) -> list[Reservation]:
        if reservation_date is None:
            raise ValueError("reservation_date is required")
        return [
            reservation
            for reservation in self._active_reservations()
            if reservation.reservation_date == reservation_date
        ]

    def _reserved_quantity_for_slot(
        self,
        reservation_date: date,
        reservation_time: time,
    ) -> int:
        return sum(
            reservation.quantity
            for reservation in self._reservations_for_slot(
                reservation_date,
                reservation_time,
            )
        )

    def _reservations_for_slot(
        self,
        reservation_date: date,
        reservation_time: time,
    ) -> list[Reservation]:
        return [
            reservation
            for reservation in self._active_reservations()
            if reservation.reservation_date == reservation_date
            and reservation.reservation_time == reservation_time
        ]

    def _active_reservations(self) -> list[Reservation]:
        return [
            reservation
            for reservation in self._reservations.values()
            if not reservation.is_cancelled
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
        ReservationService._validate_quantity(data.quantity)
        ReservationService._validate_slot(data.reservation_date, data.reservation_time)

    @staticmethod
    def _validate_quantity(quantity: int | None) -> None:
        if quantity is None:
            raise ValueError("quantity is required")
        if quantity <= 0:
            raise ValueError("quantity must be greater than zero")

    @staticmethod
    def _validate_slot(
        reservation_date: date | None,
        reservation_time: time | None,
    ) -> None:
        if reservation_date is None:
            raise ValueError("reservation_date is required")
        if reservation_time is None:
            raise ValueError("reservation_time is required")
