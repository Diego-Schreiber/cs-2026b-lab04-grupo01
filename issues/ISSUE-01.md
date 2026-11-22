# ISSUE-01: Doble reserva simultánea de un mismo paciente en la misma franja horaria

- **Módulo afectado:** `src/reservas/despues/servicio.py` (`ServicioReservas.reservar_cita`)
- **Comportamiento observado (Bug):** Solo verifica si el horario está libre, permitiendo que un mismo paciente reserve dos citas simultáneas en la misma `fecha_hora` con distintos médicos.
- **Comportamiento esperado:** Antes de bloquear el horario, verificar si el paciente ya posee una cita activa en esa misma `fecha_hora` y lanzar `DobleReservaPaciente`.
- **Prueba objetiva:** `tests/test_issues_lab10.py::test_issue_01_impide_reservar_dos_citas_mismo_horario_paciente`
