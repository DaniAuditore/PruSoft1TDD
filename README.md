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

## Persona 2 — RF02: Consultar disponibilidad

`AvailabilityService` gestiona la capacidad máxima configurable para cada
combinación de fecha y hora. La consulta `is_available` no modifica el estado;
`register_reservation` registra la ocupación que se utilizará en consultas
posteriores. Los slots se mantienen en memoria y son independientes entre sí.

### TDD evidence: RED → GREEN → REFACTOR

- **RED:** Commit `test: define reservation availability behavior` agregó cinco
  pruebas antes de crear el servicio. `py -m pytest -q` falló durante la
  colección con `ImportError: cannot import name 'AvailabilityService'`.
- **GREEN:** Commit `feat: implement reservation availability` agregó la
  capacidad por slot, el registro de ocupación y la consulta inclusiva del
  límite. `py -m pytest -q` produjo `12 passed`.
- **REFACTOR:** Commit `refactor: simplify availability slot handling`
  centralizó la validación, la creación de slots y la lectura de ocupación,
  además de declarar la capacidad predeterminada. `py -m pytest -q` continuó
  produciendo `12 passed`.
