# Informe - Módulo de Reservas

## 1. Descripción Del Módulo

El proyecto implementa un módulo de gestión de reservas para restaurante usando Python y pruebas unitarias con `pytest`. La solución no usa interfaz gráfica ni base de datos real; mantiene las reservas en memoria para concentrarse en la lógica de negocio.

El módulo permite crear reservas, consultar disponibilidad por fecha y hora, cancelar reservas existentes y consultar las reservas activas de una fecha específica. El diseño se mantuvo simple para favorecer el desarrollo incremental mediante TDD.

## 2. Diseño Inicial Del Módulo

El diseño inicial separó los datos de entrada, la entidad registrada y el servicio que ejecuta las reglas de negocio. Esta separación permitió que las pruebas guiaran la evolución del módulo sin mezclar lógica de dominio con detalles de persistencia o interfaz.

Componentes principales y responsabilidades:

- `ReservationInput`: contiene los datos obligatorios para solicitar una reserva: nombre del cliente, cantidad de personas, fecha y hora.
- `Reservation`: representa una reserva registrada por el sistema, incluyendo código único, datos del cliente, fecha, hora, cantidad de personas y estado de cancelación.
- `ReservationService`: concentra los casos de uso del módulo: crear reservas, validar datos obligatorios, generar códigos, calcular disponibilidad, cancelar reservas y listar reservas por fecha.
- Almacenamiento en memoria: se usa un diccionario interno de reservas, indexado por código, para evitar dependencias externas y mantener las pruebas rápidas.

Reglas de negocio definidas para pruebas:

- Una reserva válida debe generar un código único.
- El nombre del cliente, cantidad, fecha y hora son obligatorios.
- La cantidad de personas debe ser mayor que cero.
- La capacidad máxima por horario debe ser configurable.
- Una reserva no debe crearse si supera la capacidad disponible del horario.
- Una reserva cancelada debe liberar capacidad.
- No se puede cancelar un código inexistente.
- No se puede cancelar dos veces la misma reserva.
- La consulta por fecha debe retornar reservas activas de esa fecha.
- Las reservas canceladas se excluyen del listado por fecha.

[PERSONA 1: FOTO AQUI DE DISEÑO INICIAL, abre `src/reservation/service.py` y toma un pantallazo donde se vean las clases `ReservationInput`, `Reservation` y `ReservationService`. La foto debe mostrar que las responsabilidades están separadas entre datos de entrada, reserva registrada y servicio de dominio.]

## 3. Requerimientos Implementados

RF01 crear una reserva: se valida nombre del cliente, cantidad de personas, fecha y hora. También se rechazan cantidades menores o iguales a cero y se genera un código único secuencial.

RF02 consultar disponibilidad: el servicio permite configurar la capacidad máxima por horario mediante `capacity_per_slot`. La disponibilidad se calcula usando solo reservas activas del mismo día y hora.

RF03 cancelar una reserva: el servicio cancela reservas usando su código, rechaza códigos inexistentes y rechaza reservas previamente canceladas.

RF04 consultar reservas: el servicio permite obtener reservas activas de una fecha determinada. El diseño elegido excluye las reservas canceladas del listado por defecto.

Pruebas asociadas a RF01:

- `test_create_reservation_with_valid_data`.
- `test_create_rejects_missing_required_data`.
- `test_create_rejects_non_positive_quantity`.
- `test_create_generates_unique_codes`.

Pruebas asociadas a RF02:

- `test_has_availability_when_slot_is_empty`.
- `test_create_rejects_when_requested_quantity_exceeds_available_capacity`.
- `test_create_allows_reservation_that_exactly_completes_capacity`.
- `test_create_rejects_reservation_that_exceeds_capacity_after_existing_reservations`.

Pruebas asociadas a RF03:

- `test_cancel_with_valid_code_marks_reservation_as_cancelled`.
- `test_cancel_with_nonexistent_code_raises_error`.
- `test_cancel_already_cancelled_reservation_raises_error`.
- `test_cancel_releases_reserved_capacity`.

Pruebas asociadas a RF04:

- `test_capacity_is_available_again_after_cancellation`.
- `test_list_reservations_by_date_returns_active_reservations_for_that_date`.
- `test_list_reservations_by_date_returns_empty_list_for_date_without_reservations`.
- `test_list_reservations_by_date_excludes_cancelled_reservations_by_default`.

[PERSONA 1: FOTO AQUI DE PRUEBAS RF01, abre `tests/test_reservation_service.py` y toma un pantallazo donde se vean las pruebas `test_create_reservation_with_valid_data`, `test_create_rejects_missing_required_data`, `test_create_rejects_non_positive_quantity` y `test_create_generates_unique_codes`.]

[PERSONA 2: FOTO AQUI DE PRUEBAS RF02, abre `tests/test_reservation_service.py` y toma un pantallazo donde se vean las pruebas de disponibilidad, capacidad insuficiente, capacidad exacta y reserva que supera capacidad.]

[PERSONA 3: FOTO AQUI DE PRUEBAS RF03, abre `tests/test_reservation_service.py` y toma un pantallazo donde se vean las pruebas de cancelación con código válido, código inexistente, reserva ya cancelada y liberación de capacidad.]

[PERSONA 4: FOTO AQUI DE PRUEBAS RF04, abre `tests/test_reservation_service.py` y toma un pantallazo donde se vean las pruebas `test_capacity_is_available_again_after_cancellation` y las pruebas de `list_by_date`.]

## 4. Aplicación De TDD

### Ciclo 1: Crear Una Reserva Correctamente

Responsable: Persona 1.

Comportamiento buscado: permitir registrar una reserva válida y generar un código único.

Prueba inicial: se agregaron pruebas para crear una reserva con datos válidos, rechazar datos faltantes, rechazar cantidad inválida y verificar códigos únicos.

Pruebas asociadas: `test_create_reservation_with_valid_data`, `test_create_rejects_missing_required_data`, `test_create_rejects_non_positive_quantity` y `test_create_generates_unique_codes`.

RED: commit `7b5233c test: define reservation creation behavior`. La ejecución falló porque todavía no existía el paquete `src` ni la implementación del servicio.

GREEN: commit `f9d761d feat: implement reservation creation`. Se agregó el modelo inicial, validación mínima y generación secuencial de códigos.

REFACTOR: commit `3ba304d refactor: improve reservation service structure`. Se extrajo validación y se ordenó el almacenamiento en memoria.

Resultado: las pruebas del ciclo quedaron exitosas.

[PERSONA 1: FOTO AQUI DEL CICLO TDD 1, ejecuta `git log --oneline --reverse` desde la raíz del proyecto y toma un pantallazo donde se vean los commits `test: define reservation creation behavior`, `feat: implement reservation creation` y `refactor: improve reservation service structure`.]

[PERSONA 1: FOTO AQUI DEL CODIGO RF01, ejecuta `git show f9d761d -- src/reservation/service.py` y toma un pantallazo donde se vea la creación de reservas, la validación de datos y la generación del código `R-001`.]

### Ciclo 2: Rechazar Reserva Por Falta De Capacidad

Responsable: Persona 2.

Comportamiento buscado: impedir una nueva reserva cuando la cantidad solicitada supera la capacidad disponible del horario.

Prueba inicial: se agregaron pruebas para disponibilidad en horario vacío, capacidad insuficiente, capacidad exacta y reserva que supera capacidad después de reservas existentes.

Pruebas asociadas: `test_has_availability_when_slot_is_empty`, `test_create_rejects_when_requested_quantity_exceeds_available_capacity`, `test_create_allows_reservation_that_exactly_completes_capacity` y `test_create_rejects_reservation_that_exceeds_capacity_after_existing_reservations`.

RED: commit `9c1baf3 test: agregar pruebas de disponibilidad y consulta`. La ejecución `py -m pytest -q` produjo `20 failed, 1 passed` porque `ReservationInput` todavía no recibía fecha/hora y `ReservationService` no aceptaba `capacity_per_slot`.

GREEN: commit `1382955 feat: implementar disponibilidad y consulta de reservas`. Se incorporaron `reservation_date`, `reservation_time`, `capacity_per_slot`, `available_capacity()` y `has_availability()`.

REFACTOR: commit `ca3de4b refactor: extraer filtros de reservas activas`. Se extrajeron métodos privados para filtrar reservas activas y calcular reservas por horario.

Resultado: la suite completa quedó en `21 passed`.

[PERSONA 2: FOTO AQUI DEL RED DEL CICLO TDD 2, ejecuta `git show 9c1baf3 -- tests/test_reservation_service.py` desde la raíz del proyecto y toma un pantallazo donde se vea que primero se agregaron las pruebas de disponibilidad y capacidad.]

[PERSONA 2: FOTO AQUI DEL GREEN DEL CICLO TDD 2, ejecuta `git show 1382955 -- src/reservation/service.py` y toma un pantallazo donde se vean `capacity_per_slot`, `has_availability()` y `available_capacity()`.]

[PERSONA 2: FOTO AQUI DEL REFACTOR DEL CICLO TDD 2, ejecuta `git show ca3de4b -- src/reservation/service.py` y toma un pantallazo donde se vea la extracción de filtros de reservas activas y cálculo por horario.]

### Ciclo 3: Cancelar Una Reserva Correctamente

Responsable: Persona 3.

Comportamiento buscado: cancelar una reserva existente y cambiar su estado a cancelada.

Prueba inicial: se agregaron pruebas de cancelación con código válido, código inexistente, reserva ya cancelada y liberación de capacidad total.

Pruebas asociadas: `test_cancel_with_valid_code_marks_reservation_as_cancelled`, `test_cancel_with_nonexistent_code_raises_error`, `test_cancel_already_cancelled_reservation_raises_error` y `test_cancel_releases_reserved_capacity`.

RED: commit `2608331 test: agregar pruebas para cancelacion de reservas`. La ejecución falló con `AttributeError` porque faltaban `cancel()` y `total_reserved_quantity()`.

GREEN: commit `0d162ac feat: implementar cancelacion de reservas`. Se agregó `cancel()`, `total_reserved_quantity()` e `is_cancelled`.

REFACTOR: commit `6230505 refactor: extraer busqueda de reserva existente`. Se extrajo `_get_existing()` para centralizar la búsqueda y validación de código.

Resultado: las pruebas de cancelación quedaron exitosas.

[PERSONA 3: FOTO AQUI DEL RED DEL CICLO TDD 3, ejecuta `git show 2608331 -- tests/test_reservation_service.py` y toma un pantallazo donde se vean las pruebas de cancelación agregadas antes de la implementación.]

[PERSONA 3: FOTO AQUI DEL GREEN DEL CICLO TDD 3, ejecuta `git show 0d162ac -- src/reservation/service.py` y toma un pantallazo donde se vea `cancel()`, `is_cancelled` y `total_reserved_quantity()`.]

[PERSONA 3: FOTO AQUI DEL REFACTOR DEL CICLO TDD 3, ejecuta `git show 6230505 -- src/reservation/service.py` y toma un pantallazo donde se vea el método `_get_existing()`.]

### Ciclo 4: Recuperar Disponibilidad Después De Cancelar

Responsable: Persona 4.

Comportamiento buscado: liberar la capacidad de un horario al cancelar una reserva y permitir consultar reservas por fecha.

Prueba inicial: se agregó `test_capacity_is_available_again_after_cancellation` junto con pruebas de `list_by_date()` para fechas con reservas, fechas sin reservas y exclusión de canceladas.

Pruebas asociadas: `test_capacity_is_available_again_after_cancellation`, `test_list_reservations_by_date_returns_active_reservations_for_that_date`, `test_list_reservations_by_date_returns_empty_list_for_date_without_reservations` y `test_list_reservations_by_date_excludes_cancelled_reservations_by_default`.

RED: commit `9c1baf3 test: agregar pruebas de disponibilidad y consulta`. Las pruebas fallaron porque no existían las APIs de capacidad por horario ni consulta por fecha.

GREEN: commit `1382955 feat: implementar disponibilidad y consulta de reservas`. Se ajustó el cálculo de disponibilidad para ignorar reservas canceladas y se implementó `list_by_date()`.

REFACTOR: commit `ca3de4b refactor: extraer filtros de reservas activas`. Se reutilizó `_active_reservations()` para mantener una sola regla sobre reservas canceladas.

Resultado: la suite completa quedó en `21 passed`.

[PERSONA 4: FOTO AQUI DEL RED DEL CICLO TDD 4, ejecuta `git show 9c1baf3 -- tests/test_reservation_service.py` y toma un pantallazo donde se vean `test_capacity_is_available_again_after_cancellation` y las pruebas de `list_by_date()`.]

[PERSONA 4: FOTO AQUI DEL GREEN DEL CICLO TDD 4, ejecuta `git show 1382955 -- src/reservation/service.py` y toma un pantallazo donde se vea la implementación de `list_by_date()` y el cálculo de capacidad que ignora reservas canceladas.]

[PERSONA 4: FOTO AQUI DEL RESULTADO DEL CICLO TDD 4, ejecuta `py -m pytest tests/test_reservation_service.py -q -k "capacity_is_available_again or list_reservations_by_date"` y toma un pantallazo donde se vea que las pruebas de recuperación de capacidad y consulta por fecha pasan.]

## 5. Resultados De Las Pruebas

Responsable: Persona 5.

Comando ejecutado:

```text
py -m pytest -q
```

Evidencia de ejecución completa:

```text
.....................                                                    [100%]
21 passed in 0.02s
```

Total de pruebas: 21.

Pruebas exitosas: 21.

Pruebas fallidas: 0.

[PERSONA 5: FOTO AQUI DE EJECUCION COMPLETA DE PRUEBAS, ejecuta `py -m pytest -q` desde la raíz del proyecto y toma un pantallazo donde se vea `21 passed` y el porcentaje `[100%]`.]

[PERSONA 5: FOTO AQUI DEL ESTADO FINAL DEL REPOSITORIO, ejecuta `git branch --show-current` y luego `git status` desde la raíz del proyecto. Toma un pantallazo donde se vea que estás en `main` y que no hay cambios pendientes.]

[PERSONA 5: FOTO AQUI DEL HISTORIAL DE COMMITS TDD, ejecuta `git log --oneline -14` y toma un pantallazo donde se vean los commits `test`, `feat`, `refactor`, `docs` y los merges realizados.]

[PERSONA 5: FOTO AQUI DEL README CON INSTRUCCIONES, abre `README.md` y toma un pantallazo donde se vea la sección `Ejecutar Pruebas` con el comando `py -m pytest -q`.]

## 6. Reflexión Final

Responsable: Persona 5.

TDD influyó en el diseño porque las pruebas obligaron a definir primero el comportamiento observable del módulo. La API terminó separando los datos de entrada (`ReservationInput`), el estado registrado (`Reservation`) y las operaciones del caso de uso (`ReservationService`).

Durante las refactorizaciones se extrajeron responsabilidades repetidas, especialmente la búsqueda de reservas existentes y el filtrado de reservas activas. Esto redujo duplicación y dejó una sola regla para excluir reservas canceladas en cálculos de disponibilidad y consultas.

La principal dificultad fue escribir pruebas antes de tener cerrada la forma final del modelo, especialmente cuando aparecieron fecha, hora y capacidad por horario. El ciclo RED ayudó a detectar esa brecha temprano y el ciclo GREEN permitió implementar solo lo necesario para satisfacer los casos definidos.

[PERSONA 5: FOTO AQUI DE INTEGRACION FINAL, abre `src/reservation/service.py` y toma un pantallazo donde se vean juntas las operaciones `create()`, `has_availability()`, `cancel()` y `list_by_date()`.]

## 7. Commits Y Rama

Rama de integración usada: `feature/persona5-integracion`.

Rama final del entregable: `main`.

Commits relevantes de integración:

- `9c1baf3 test: agregar pruebas de disponibilidad y consulta`.
- `1382955 feat: implementar disponibilidad y consulta de reservas`.
- `ca3de4b refactor: extraer filtros de reservas activas`.
- `67aad4c docs: completar reporte de integracion y resultados`.
- `1b88170 Merge branch 'feature/persona5-integracion'`.
- `docs: ampliar informe con evidencias visuales`.
