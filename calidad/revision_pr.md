# Revisión del Pull Request #22 — HU-12 Reprogramación Segura
- Orden de bloqueo determinista por `horario_id` para evitar deadlocks en reprogramaciones simultáneas.
- Falso positivo IA descartado: no envolver `enviar_recordatorio` en `try/except` genérico para no ocultar fallos de auditoría.
- Hallazgo humano: verificación explícita de `tenant_id` antes de liberar el horario origen.
