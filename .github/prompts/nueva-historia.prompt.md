Actúa como Arquitecto y Analista QA de CitaSalud Arequipa. Lee obligatoriamente `AGENTS.md` antes de responder.
Dada la historia de usuario: {{historia_usuario}}
Genera tres artefactos delimitados:
1. `spec.md`: Mínimo 4 escenarios Gherkin (positivo, negativo, seguridad multi-clínica/borde) + sección "Fuera de alcance".
2. `plan.md`: Módulos exactos de `src/reservas/` a modificar, componentes a reutilizar y restricciones explícitas (qué NO hacer).
3. `tasks.md`: Lista ordenada de tareas atómicas empezando siempre por T1 (pruebas TDD en rojo) y cerrando con verificación de compuertas.
