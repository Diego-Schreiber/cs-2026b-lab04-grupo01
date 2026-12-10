# Especificación: Reprogramación Segura de Cita Médica (HU-12)
## Escenarios de Aceptación (Gherkin)
- **Escenario 1 (Positivo - Reprogramación exitosa):** Cita en estado `RESERVADA` o `CONFIRMADA` (>2h), horario destino libre de misma especialidad y misma clínica (`tenant_id`). Libera H1, ocupa H2, actualiza cita y envía notificación.
- **Escenario 2 (Negativo - Anticipación < 2 horas):** Lanza `CancelacionTardia`, H1 permanece ocupado y H2 permanece libre.
- **Escenario 3 (Negativo - Cupo destino ocupado o estado final):** Lanza `CupoNoDisponible` o `ReprogramacionInvalida` sin liberar H1.
- **Escenario 4 (Seguridad Multi-clínica):** Horario destino de otra clínica (`tenant_id` distinto) lanza `AccesoMultiClinicaDenegado`.
- **Escenario 5 (Caso Borde - Mismo horario):** Reprogramar hacia el mismo horario lanza `ReprogramacionInvalida`.
