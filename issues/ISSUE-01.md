# ISSUE-01: Doble reserva simultánea de un mismo paciente en la misma franja horaria
- **Módulo:** `src/reservas/servicios.py` (`ServicioReservas.reservar_cita`)
- **Bug:** Solo verifica si el horario está libre, permitiendo que un paciente reserve dos citas en la misma `fecha_hora`.
- **Esperado:** Verificar `tiene_cita_en_fecha` y lanzar `DobleReservaPaciente`.
