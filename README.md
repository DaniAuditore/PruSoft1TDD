# PruSoft1TDD

Módulo de gestión de reservas para restaurante desarrollado con TDD. La solución se enfoca en la lógica de dominio y usa almacenamiento en memoria.

## Componentes

- `ReservationInput`: datos requeridos para crear una reserva: cliente, cantidad de personas, fecha y hora.
- `Reservation`: reserva persistida en memoria, con código único e indicador de cancelación.
- `ReservationService`: servicio de aplicación que valida reglas de negocio, crea reservas, consulta disponibilidad, cancela reservas y lista reservas por fecha.

## Requerimientos Implementados

- RF01 crear reserva: valida datos obligatorios, cantidad positiva y genera códigos `R-001`, `R-002`, etc.
- RF02 consultar disponibilidad: usa una capacidad máxima configurable por horario, con valor por defecto de 30 personas.
- RF03 cancelar reserva: permite cancelar con código válido, rechaza códigos inexistentes y reservas ya canceladas.
- RF04 consultar reservas: lista reservas activas de una fecha determinada y excluye canceladas por defecto.

## Requisitos Técnicos

- Python 3.10 o superior.
- `pytest` instalado en el entorno.

## Ejecutar Pruebas

Desde la raíz del repositorio:

```text
py -m pytest -q
```

Si `pytest` no está instalado:

```text
py -m pip install pytest
```

## Evidencia TDD

### Ciclo 1: creación correcta de reserva

Comportamiento: crear una reserva válida con código único.

RED: commit `7b5233c test: define reservation creation behavior`; `py -m pytest -q` falló porque todavía no existía el paquete `src`.

GREEN: commit `f9d761d feat: implement reservation creation`; la creación, validación básica y generación de código pasaron las pruebas.

REFACTOR: commit `3ba304d refactor: improve reservation service structure`; se extrajo validación y se ordenó el almacenamiento en memoria.

### Ciclo 2: rechazo por capacidad insuficiente

Comportamiento: rechazar una reserva cuando la cantidad solicitada supera la capacidad disponible del horario.

RED: commit `9c1baf3 test: agregar pruebas de disponibilidad y consulta`; `py -m pytest -q` produjo `20 failed, 1 passed` porque `ReservationInput` no tenía fecha/hora y `ReservationService` no aceptaba `capacity_per_slot`.

GREEN: commit `1382955 feat: implementar disponibilidad y consulta de reservas`; se agregó capacidad configurable, validación por horario y rechazo con `insufficient availability`.

REFACTOR: commit `ca3de4b refactor: extraer filtros de reservas activas`; se extrajeron filtros reutilizables para reservas activas y cálculo por horario.

### Ciclo 3: cancelación correcta

Comportamiento: cancelar una reserva existente y marcarla como cancelada.

RED: commit `2608331 test: agregar pruebas para cancelacion de reservas`; `py -m pytest -q` falló con `AttributeError` porque no existían `cancel()` ni `total_reserved_quantity()`.

GREEN: commit `0d162ac feat: implementar cancelacion de reservas`; se agregó `cancel()`, `total_reserved_quantity()` e `is_cancelled`.

REFACTOR: commit `6230505 refactor: extraer busqueda de reserva existente`; se extrajo `_get_existing()` para centralizar la búsqueda por código.

### Ciclo 4: recuperación de disponibilidad al cancelar

Comportamiento: liberar capacidad después de cancelar una reserva y permitir consultar reservas por fecha.

RED: commit `9c1baf3 test: agregar pruebas de disponibilidad y consulta`; incluyó `test_capacity_is_available_again_after_cancellation` y pruebas de `list_by_date()` que fallaron porque la API no existía.

GREEN: commit `1382955 feat: implementar disponibilidad y consulta de reservas`; la cancelación empezó a liberar capacidad por horario y se implementó `list_by_date()`.

REFACTOR: commit `ca3de4b refactor: extraer filtros de reservas activas`; se evitó duplicación en consultas de reservas activas.

## Resultados Finales

Ejecución completa:

```text
py -m pytest -q
.....................                                                    [100%]
21 passed in 0.02s
```

Total de pruebas: 21.

Pruebas exitosas: 21.

Pruebas fallidas: 0.

## Reporte

El reporte breve de entrega está en `reporte/informe.md`.
