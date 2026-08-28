# Informe - Módulo de Reservas

## 1. Descripción Del Módulo

El proyecto implementa un módulo de gestión de reservas para restaurante usando Python y pruebas unitarias con `pytest`. La solución no usa interfaz gráfica ni base de datos real; mantiene las reservas en memoria para concentrarse en la lógica de negocio.

Componentes principales:

- `ReservationInput`: representa los datos obligatorios que entrega el usuario al solicitar una reserva.
- `Reservation`: representa una reserva registrada con código único, datos del cliente, fecha, hora, cantidad de personas y estado de cancelación.
- `ReservationService`: concentra las operaciones del dominio: crear reservas, validar disponibilidad, cancelar reservas, consultar capacidad disponible y listar reservas por fecha.

## 2. Requerimientos Implementados

RF01 crear una reserva: se valida nombre del cliente, cantidad de personas, fecha y hora. También se rechazan cantidades menores o iguales a cero y se genera un código único secuencial.

RF02 consultar disponibilidad: el servicio permite configurar la capacidad máxima por horario mediante `capacity_per_slot`. La disponibilidad se calcula usando solo reservas activas del mismo día y hora.

RF03 cancelar una reserva: el servicio cancela reservas usando su código, rechaza códigos inexistentes y rechaza reservas previamente canceladas.

RF04 consultar reservas: el servicio permite obtener reservas activas de una fecha determinada. El diseño elegido excluye las reservas canceladas del listado por defecto.

Reglas de negocio cubiertas por pruebas:

- Creación correcta de reservas.
- Validación de datos obligatorios.
- Rechazo de cantidad de personas inválida.
- Generación de códigos únicos.
- Disponibilidad con horario vacío.
- Rechazo por capacidad insuficiente.
- Aceptación de reserva que completa exactamente la capacidad.
- Cancelación con código válido.
- Cancelación con código inexistente.
- Cancelación de una reserva ya cancelada.
- Liberación y recuperación de capacidad después de cancelar.
- Consulta de reservas por fecha.
- Fecha sin reservas.
- Exclusión de reservas canceladas en consultas.

## 3. Aplicación De TDD

### Ciclo 1: Crear Una Reserva Correctamente

Comportamiento buscado: permitir registrar una reserva válida y generar un código único.

Prueba inicial: se agregaron pruebas para crear una reserva con datos válidos, rechazar datos faltantes, rechazar cantidad inválida y verificar códigos únicos.

RED: commit `7b5233c test: define reservation creation behavior`. La ejecución falló porque todavía no existía el paquete `src` ni la implementación del servicio.

GREEN: commit `f9d761d feat: implement reservation creation`. Se agregó el modelo inicial, validación mínima y generación secuencial de códigos.

REFACTOR: commit `3ba304d refactor: improve reservation service structure`. Se extrajo validación y se ordenó el almacenamiento en memoria.

Resultado: las pruebas del ciclo quedaron exitosas.

### Ciclo 2: Rechazar Reserva Por Falta De Capacidad

Comportamiento buscado: impedir una nueva reserva cuando la cantidad solicitada supera la capacidad disponible del horario.

Prueba inicial: se agregaron pruebas para disponibilidad en horario vacío, capacidad insuficiente, capacidad exacta y reserva que supera capacidad después de reservas existentes.

RED: commit `9c1baf3 test: agregar pruebas de disponibilidad y consulta`. La ejecución `py -m pytest -q` produjo `20 failed, 1 passed` porque `ReservationInput` todavía no recibía fecha/hora y `ReservationService` no aceptaba `capacity_per_slot`.

GREEN: commit `1382955 feat: implementar disponibilidad y consulta de reservas`. Se incorporaron `reservation_date`, `reservation_time`, `capacity_per_slot`, `available_capacity()` y `has_availability()`.

REFACTOR: commit `ca3de4b refactor: extraer filtros de reservas activas`. Se extrajeron métodos privados para filtrar reservas activas y calcular reservas por horario.

Resultado: la suite completa quedó en `21 passed`.

### Ciclo 3: Cancelar Una Reserva Correctamente

Comportamiento buscado: cancelar una reserva existente y cambiar su estado a cancelada.

Prueba inicial: se agregaron pruebas de cancelación con código válido, código inexistente, reserva ya cancelada y liberación de capacidad total.

RED: commit `2608331 test: agregar pruebas para cancelacion de reservas`. La ejecución falló con `AttributeError` porque faltaban `cancel()` y `total_reserved_quantity()`.

GREEN: commit `0d162ac feat: implementar cancelacion de reservas`. Se agregó `cancel()`, `total_reserved_quantity()` e `is_cancelled`.

REFACTOR: commit `6230505 refactor: extraer busqueda de reserva existente`. Se extrajo `_get_existing()` para centralizar la búsqueda y validación de código.

Resultado: las pruebas de cancelación quedaron exitosas.

### Ciclo 4: Recuperar Disponibilidad Después De Cancelar

Comportamiento buscado: liberar la capacidad de un horario al cancelar una reserva y permitir consultar reservas por fecha.

Prueba inicial: se agregó `test_capacity_is_available_again_after_cancellation` junto con pruebas de `list_by_date()` para fechas con reservas, fechas sin reservas y exclusión de canceladas.

RED: commit `9c1baf3 test: agregar pruebas de disponibilidad y consulta`. Las pruebas fallaron porque no existían las APIs de capacidad por horario ni consulta por fecha.

GREEN: commit `1382955 feat: implementar disponibilidad y consulta de reservas`. Se ajustó el cálculo de disponibilidad para ignorar reservas canceladas y se implementó `list_by_date()`.

REFACTOR: commit `ca3de4b refactor: extraer filtros de reservas activas`. Se reutilizó `_active_reservations()` para mantener una sola regla sobre reservas canceladas.

Resultado: la suite completa quedó en `21 passed`.

## 4. Resultados De Las Pruebas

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

## 5. Reflexión Final

TDD influyó en el diseño porque las pruebas obligaron a definir primero el comportamiento observable del módulo. La API terminó separando los datos de entrada (`ReservationInput`), el estado registrado (`Reservation`) y las operaciones del caso de uso (`ReservationService`).

Durante las refactorizaciones se extrajeron responsabilidades repetidas, especialmente la búsqueda de reservas existentes y el filtrado de reservas activas. Esto redujo duplicación y dejó una sola regla para excluir reservas canceladas en cálculos de disponibilidad y consultas.

La principal dificultad fue escribir pruebas antes de tener cerrada la forma final del modelo, especialmente cuando aparecieron fecha, hora y capacidad por horario. El ciclo RED ayudó a detectar esa brecha temprano y el ciclo GREEN permitió implementar solo lo necesario para satisfacer los casos definidos.

## 6. Commits Y Rama

Rama de integración: `feature/persona5-integracion`.

Commits nuevos de integración:

- `9c1baf3 test: agregar pruebas de disponibilidad y consulta`.
- `1382955 feat: implementar disponibilidad y consulta de reservas`.
- `ca3de4b refactor: extraer filtros de reservas activas`.
- `docs: completar reporte de integracion y resultados`.
