# ISSUE-02: Regresión en cancelación de cita CONFIRMADA
- **Módulo:** `src/reservas/entidades.py` (`Cita.cancelar`)
- **Bug:** Al cancelar una cita `CONFIRMADA` omite liberar el horario (`_horario.liberar()`) y verificar anticipación >= 2h (`CancelacionTardia`).
- **Esperado:** Liberar el cupo si falta >= 2h y lanzar `CancelacionTardia` si falta < 2h.
