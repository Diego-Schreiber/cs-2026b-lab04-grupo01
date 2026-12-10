# Registro de Sesión TDD con Asistente de IA — HU-12 (CitaSalud Arequipa)

- **Asistente utilizado:** GitHub Copilot (Modo Agente) + Claude Code
- **Archivo de reglas activo:** `AGENTS.md` / `CLAUDE.md`
- **Historia:** HU-12 — Reprogramación segura de cita médica con aislamiento multi-clínica (`tenant_id`) y anticipación mínima de 2 horas.

| Tarea | Prompt / Comando | Resumen de respuesta de la IA | Decisión del equipo y motivo |
| :--- | :--- | :--- | :--- |
| **T1 (Rojo TDD)** | *"Genera 6 pruebas pytest para los 5 escenarios de `docs/lab12/spec.md` sin tocar `src/`."* | Generó `tests/test_reprogramacion.py` cubriendo éxito, `<2h`, cupo ocupado, estado atendida, cruce entre clínicas y mismo horario. | **ACEPTADA:** Se verificó que todas fallaran antes de escribir código de producción. |
| **T2 (Dominio)** | `/implementar-tarea T2` | Implementó `Cita.reprogramar()` en `src/reservas/entidades.py` y las excepciones de dominio. | **CORREGIDA:** Se aseguró que `nuevo_horario._tenant_id` y disponibilidad se validen *antes* de liberar el horario origen. |
| **T3 (Puerto)** | `/implementar-tarea T3` | Añadió `obtener_cita(cita_id)` en `RepositorioAgenda` (`src/reservas/puertos.py`). | **ACEPTADA:** Mantiene compatibilidad hacia atrás con repositorios existentes. |
| **T4 (Servicio)** | `/implementar-tarea T4` | Implementó `ServicioReservas.reprogramar_cita()` en `src/reservas/servicios.py`. | **ACEPTADA CON AJUSTE:** Se ordenó el bloqueo de horarios por ID (`sorted(..., key=str)`) para prevenir deadlocks. |
| **T5 (Compuertas)** | `python calidad/verificar.py src.reservas.servicios` | Ejecutó las 7 compuertas (`ruff`, `mypy`, `radon`, lista blanca, `pytest`, cobertura e `import-linter`). | **ACEPTADA:** 7/7 compuertas aprobadas (`CC <= 5`, cobertura >= 85%, 0 errores). |
