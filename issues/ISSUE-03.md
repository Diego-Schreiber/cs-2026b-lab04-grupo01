# ISSUE-03: Guardrail de catálogo rechaza especialidades sin tilde Unicode

- **Módulo afectado:** `src/reservas/ia/guardrails.py` (`EspecialidadDelCatalogo`)
- **Comportamiento observado (Bug):** Compara cadenas en minúsculas sin normalizar tildes Unicode, rechazando `'Cardiologia'` cuando el catálogo registra `'Cardiología'`.
- **Comportamiento esperado:** Normalizar acentos (`unicodedata` NFD/ASCII) antes de comparar contra el catálogo oficial de CitaSalud Arequipa.
- **Prueba objetiva:** `tests/test_issues_lab10.py::test_issue_03_guardrail_acepta_especialidad_con_y_sin_tilde`
