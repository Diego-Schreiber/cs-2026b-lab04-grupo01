# Tareas Atómicas (HU-12)
- [x] T1 (Red - TDD): Escribir pruebas unitarias para los 5 escenarios en `tests/test_reprogramacion.py`.
- [x] T2 (Dominio): Implementar `Cita.reprogramar()` y excepciones `CupoNoDisponible`, `AccesoMultiClinicaDenegado`, `ReprogramacionInvalida`.
- [x] T3 (Puerto): Añadir `obtener_cita(cita_id)` en `RepositorioAgenda`.
- [x] T4 (Servicio): Orquestar `ServicioReservas.reprogramar_cita()` con bloqueo determinista y notificación.
- [x] T5 (Compuertas): Verificar 7/7 compuertas en verde con `python calidad/verificar.py src.reservas.servicios`.
