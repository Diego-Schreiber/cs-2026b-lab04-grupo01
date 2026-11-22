# ISSUE-03: Guardrail de catálogo rechaza especialidades sin tilde Unicode
- **Módulo:** `src/reservas/ia/guardrails.py` (`EspecialidadDelCatalogo`)
- **Bug:** Compara en minúsculas sin normalizar acentos Unicode, rechazando `'Cardiologia'`.
- **Esperado:** Normalizar acentos NFD/ASCII antes de validar contra el catálogo.
