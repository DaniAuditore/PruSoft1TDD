"""Availability rules for restaurant reservation time slots."""


DEFAULT_CAPACITY_PER_SLOT = 30
Slot = tuple[str, str]


class AvailabilityService:
    """Track occupied people and check capacity for each date and time."""

    def __init__(self, capacity_per_slot: int = DEFAULT_CAPACITY_PER_SLOT) -> None:
        if capacity_per_slot <= 0:
            raise ValueError("capacity_per_slot must be greater than zero")

        self._capacity_per_slot = capacity_per_slot
        self._occupied_by_slot: dict[Slot, int] = {}

    @property
    def capacity_per_slot(self) -> int:
        """Return the configured maximum number of people per slot."""

        return self._capacity_per_slot

    def is_available(self, reservation_date: str, reservation_time: str, quantity: int) -> bool:
        self._validate_quantity(quantity)
        slot = self._build_slot(reservation_date, reservation_time)
        return self._has_capacity(slot, quantity)

    def register_reservation(
        self,
        reservation_date: str,
        reservation_time: str,
        quantity: int,
    ) -> None:
        self._validate_quantity(quantity)
        slot = self._build_slot(reservation_date, reservation_time)
        if not self._has_capacity(slot, quantity):
            raise ValueError("reservation exceeds slot capacity")

        self._occupied_by_slot[slot] = self._occupied_for(slot) + quantity

    def _has_capacity(self, slot: Slot, quantity: int) -> bool:
        return self._occupied_for(slot) + quantity <= self._capacity_per_slot

    def _occupied_for(self, slot: Slot) -> int:
        return self._occupied_by_slot.get(slot, 0)

    @staticmethod
    def _build_slot(reservation_date: str, reservation_time: str) -> Slot:
        if not reservation_date:
            raise ValueError("reservation_date is required")
        if not reservation_time:
            raise ValueError("reservation_time is required")
        return reservation_date, reservation_time

    @staticmethod
    def _validate_quantity(quantity: int) -> None:
        if quantity <= 0:
            raise ValueError("quantity must be greater than zero")
