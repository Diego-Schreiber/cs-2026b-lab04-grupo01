# AGENTS.md — Constitución Técnica para Asistentes de IA (CitaSalud Arequipa)

## 1. Arquitectura y Reglas Inviolables (ADR-001 a ADR-010)
- Estilo: Monolito modular en Python 3.12 ubicado en `src/reservas/`.
- Fronteras de dependencia (`import-linter`): `src/reservas/entidades.py` y `src/reservas/estado_cita.py` NO pueden importar `servicios.py`, `puertos.py` ni `adaptador_whatsapp.py`.
- Patrones vigentes: State (`entidades.py`, `estado_cita.py`), Ports & Adapters (`puertos.py`, `servicios.py`), Guardrails deterministas (`ia/guardrails.py`).
- Aislamiento Multi-clínica (ADR-008): Toda operación de consulta/reserva/reprogramación exige `tenant_id` explícito; prohibido cruzar horarios entre clínicas rivales.

## 2. Lista Blanca de Dependencias Aprobadas (`calidad/dependencias_aprobadas.txt`)
- Producción: `pydantic`, `jsonschema`, `pybreaker`, `redis`, `mcp`.
- Calidad y Pruebas: `pytest`, `pytest-cov`, `ruff`, `mypy`, `radon`, `bandit`, `import-linter`, `pip-audit`.
- PROHIBIDO agregar librerías externas fuera de esta lista sin aprobación humana y actualización de ADR.

## 3. Flujo Obligatorio de Trabajo (SDD + TDD)
1. Leer `docs/lab12/spec.md`, `docs/lab12/plan.md` y `docs/lab12/tasks.md` antes de escribir código.
2. Nunca modificar pruebas existentes para forzar que pasen.
3. Ejecutar `python calidad/verificar.py src.reservas.servicios` antes de cada commit; complejidad ciclomática máxima permitida por bloque: CC <= 8.
