# PruSoft1TDD
First assignment for the software testing course

## Persona 1 — RF01: Create a reservation

The initial Python design keeps the domain model (`Reservation`), input boundary
(`ReservationInput`), and application behavior (`ReservationService`) separate.
The service validates required customer data and positive quantity, then generates
the reservation code (`R-001`, `R-002`, ...) rather than accepting it from callers.
Storage is intentionally in-memory so the module remains small and extensible.

### TDD evidence: RED → GREEN → REFACTOR

- **RED:** Commit `test: define reservation creation behavior` added the tests
  first. Running `py -m pytest -q` failed during collection because the `src`
  package did not exist yet.
- **GREEN:** Commit `feat: implement reservation creation` added the minimum
  validation, creation, and sequential code generation. Running `py -m pytest -q`
  produced `7 passed`.
- **REFACTOR:** Commit `refactor: improve reservation service structure` extracts
  validation, uses a dictionary for in-memory storage, and keeps the code
  counter explicit. Running `py -m pytest -q` still produces `7 passed`.

### Run the test suite

From the repository root:

```text
py -m pytest -q
```

## Persona 3 — RF03: Cancel a reservation

Cancellation reuses the existing in-memory `ReservationService`. A reservation
now carries an `is_cancelled` flag; cancelling replaces the stored reservation
with a copy where that flag is `True` instead of removing it, so cancelled
reservations remain queryable. `total_reserved_quantity()` sums the quantity
of active (non-cancelled) reservations, demonstrating that capacity is
released once a reservation is cancelled.

### TDD evidence: RED → GREEN → REFACTOR (Ciclo TDD 3)

- **Comportamiento:** cancelación correcta de una reserva, incluyendo código
  inexistente, reserva ya cancelada y liberación de capacidad tras cancelar.
- **RED:** Commit `test: agregar pruebas para cancelacion de reservas` added
  `test_cancel_with_valid_code_marks_reservation_as_cancelled`,
  `test_cancel_with_nonexistent_code_raises_error`,
  `test_cancel_already_cancelled_reservation_raises_error`, and
  `test_cancel_releases_reserved_capacity`. Running `py -m pytest -q` failed
  with `AttributeError: 'ReservationService' object has no attribute 'cancel'`
  (and `'total_reserved_quantity'`), since neither method existed yet.
- **GREEN:** Commit `feat: implementar cancelacion de reservas` added
  `ReservationService.cancel()` and `total_reserved_quantity()`, plus an
  `is_cancelled` field on `Reservation`. Running `py -m pytest -q` produced
  `11 passed`.
- **REFACTOR:** Commit `refactor: extraer busqueda de reserva existente`
  extracted the duplicated lookup-and-validate logic from `cancel()` into a
  private `_get_existing()` helper, and updated module/class docstrings to
  reflect that the service now also handles cancellation. Running
  `py -m pytest -q` still produced `11 passed`.

## Persona 4 — RF04: Consultar reservas y recuperar capacidad

Las reservas pueden asociarse a una fecha mediante `reservation_date`. El
método `get_by_date()` devuelve, en orden de creación, solamente las reservas
activas de la fecha solicitada; una fecha sin reservas devuelve una lista
vacía. Las reservas canceladas permanecen almacenadas, pero no aparecen en la
consulta ni cuentan como capacidad ocupada. Para conservar el comportamiento
anterior, `total_reserved_quantity()` admite una fecha opcional y, si se omite,
calcula la ocupación activa total.

### Pruebas de consulta y recuperación de capacidad

- `test_get_reservations_by_date_returns_only_matching_reservations` comprueba
  el filtrado por una fecha determinada.
- `test_get_reservations_by_date_returns_multiple_reservations` comprueba que
  se devuelvan varias reservas de la misma fecha.
- `test_get_reservations_by_date_returns_empty_list_when_none_exist` comprueba
  el resultado para una fecha sin reservas.
- `test_get_reservations_by_date_excludes_cancelled_reservations` comprueba que
  las reservas canceladas no aparezcan en la consulta.
- `test_cancel_recovers_reserved_capacity_for_date` comprueba que cancelar una
  reserva reduzca la ocupación de su fecha sin afectar otras fechas.

### Evidencia RED → GREEN → REFACTOR (Ciclo TDD 4)

- **RED:** Se agregaron primero las cinco pruebas de RF04. La ejecución con
  `py -3.12 -m pytest -q` produjo `5 failed, 11 passed`. Los fallos esperados
  indicaron que `ReservationInput` no aceptaba `reservation_date` y que
  `ReservationService` no tenía `get_by_date()`.
- **GREEN:** Se incorporó el campo de fecha, la consulta por fecha y el filtro
  opcional por fecha para `total_reserved_quantity()`. La misma ejecución
  produjo `16 passed`.
- **REFACTOR:** Se extrajo `_active_reservations()` para compartir el filtrado
  de fecha y estado entre la consulta y el cálculo de ocupación. La suite
  completa continuó produciendo `16 passed`.
