# Bitácora Consolidada de Interacciones con IA — Lab 12 (CitaSalud Arequipa)

| N° | Contexto / Etapa | Interacción / Propuesta de la IA | Error detectado y mecanismo de detección |
| :-: | :--- | :--- | :--- |
| 1 | E1: Adaptación de `AGENTS.md` | Propuso reglas de monolito modular y lista blanca de dependencias en `calidad/dependencias_aprobadas.txt`. | **Aceptada:** Evitó importaciones entre capas y paquetes no aprobados en E3. |
| 2 | E2: Borrador de `spec.md` | Generó 3 escenarios básicos de reprogramación omitiendo aislamiento entre clínicas rivales. | **Corregida por equipo:** Se añadieron Escenario 4 (`AccesoMultiClinicaDenegado`) y Escenario 5 (mismo horario). |
| 3 | E3: Implementación T2 (`entidades.py`) | Liberaba el horario origen antes de validar si el horario destino pertenecía a la misma clínica (`tenant_id`). | **Detectado por prueba TDD (Escenario 4):** Al fallar el acceso cross-tenant, el horario origen quedaba libre erróneamente. |
| 4 | E5: Borrador *Vibe Coding* sin spec | Sugirió `dateutil.parser` (fuera de lista blanca) y acopló lógica sin validar anticipación de 2 horas. | **Detectado por compuertas C4 y C5 (`calidad/verificar.py`):** Bloqueado automáticamente por dependencias no aprobadas y fallos de aceptación. |
| 5 | E6: Experimento T-A (Agenda médico) | Omitió el caso borde cuando un médico no tiene citas programadas en la fecha consultada (`KeyError`). | **Detectado por revisión humana:** Corregido devolviendo lista vacía antes de integrar. |
| 6 | Reto Opción B: `/nueva-historia` | Generó plantilla `.github/prompts/nueva-historia.prompt.md` que encadena HU -> `spec.md` -> `plan.md` -> `tasks.md`. | **Aceptada y validada:** Probada sobre HU-14 (*Consulta auditada de historial de notificaciones*). |
