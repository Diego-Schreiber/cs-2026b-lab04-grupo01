# ADR-012: Política de Gobernanza y Uso de IA en el Desarrollo (CitaSalud Arequipa)
- **Estado:** Aceptado (28/11/2026)
- **Contexto:** La incorporación de asistentes generativos acelera la escritura de código y pruebas, pero introduce riesgos de alucinación de dependencias, erosión arquitectónica y fugas de datos sensibles (Ley N° 29733).
- **Decisión:**
  1. Uso obligatorio de `AGENTS.md` y `CLAUDE.md` como contexto técnico.
  2. Flujo SDD + TDD estricto (`spec.md` -> `plan.md` -> `tasks.md` -> pruebas en rojo -> implementación -> 7 compuertas).
  3. Compuertas obligatorias en `calidad/verificar.py` (`ruff`, `mypy`, `radon CC<=8`, lista blanca, `pytest >=85%`, `bandit`/secretos e `import-linter`).
  4. Revisión humana obligatoria y uso exclusivo de datos ficticios (`999XXXXX`).
- **Consecuencias:** Trazabilidad reproducible en CI/CD y prevención de deuda técnica generada por IA.
