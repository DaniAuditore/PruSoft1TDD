"""Availability rules for restaurant reservation time slots."""


class AvailabilityService:
    """Track occupied people and check capacity for each date and time."""

    def __init__(self, capacity_per_slot: int = 30) -> None:
        self._capacity_per_slot = capacity_per_slot
        self._reserved_people: dict[tuple[str, str], int] = {}

    def is_available(self, reservation_date: str, reservation_time: str, quantity: int) -> bool:
        slot = (reservation_date, reservation_time)
        reserved = self._reserved_people.get(slot, 0)
        return reserved + quantity <= self._capacity_per_slot

    def register_reservation(
        self,
        reservation_date: str,
        reservation_time: str,
        quantity: int,
    ) -> None:
        if not self.is_available(reservation_date, reservation_time, quantity):
            raise ValueError("reservation exceeds slot capacity")

        slot = (reservation_date, reservation_time)
        self._reserved_people[slot] = self._reserved_people.get(slot, 0) + quantity
