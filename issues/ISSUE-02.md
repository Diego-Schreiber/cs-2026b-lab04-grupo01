# ISSUE-02: Regresión en cancelación de cita CONFIRMADA (cupo no liberado y sin validar anticipación)

- **Módulo afectado:** `src/reservas/despues/estados.py` (`Confirmada.cancelar`)
- **Comportamiento observado (Bug):** Al sobrescribir `cancelar()` para auditoría, se omitió llamar a `cita.horario.liberar()` y `cita.verificar_anticipacion(ahora)`.
- **Comportamiento esperado:** Al cancelar una cita `CONFIRMADA` con >= 2h de anticipación debe liberar el horario (`ocupado=False`); con < 2h debe lanzar `CancelacionTardia`.
- **Prueba objetiva:** `tests/test_issues_lab10.py::test_issue_02_cancelar_cita_confirmada_libera_cupo_y_respeta_anticipacion`
