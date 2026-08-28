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
