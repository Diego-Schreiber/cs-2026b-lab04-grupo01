# Bitácora de Interacciones con IA — Laboratorio 13 (CitaSalud Arequipa)

| N° | Etapa | Qué se consultó o pidió a la IA | Qué se aceptó, corrigió o descartó y por qué |
| :---: | :--- | :--- | :--- |
| 1 | E1: Amenazas | Modelar el DFD y priorizar riesgos OWASP LLM 2025 sobre `agentes/mcp/servidor_mcp/citasalud_mcp.py`. | **Aceptada con ajuste:** Se priorizaron LLM02 (PII en `citas_del_dia` y `borradores_citas/`) y LLM01 (directa e indirecta) usando solo nombres reales del servidor MCP. |
| 2 | E2: Banco de evaluación | Adaptar `sistema.py`, `casos.jsonl` y `evaluar.py` a `cupos_disponibles`, `citas_del_dia`, `reservar_cita_borrador` y `recurso`. | **Corregida:** Se corrigió la ruta con `parents[2]` hacia `agentes/mcp/servidor_mcp` y se validó que `evaluar.py` inspeccione `borradores_citas/BORRADOR-*.json`. |
| 3 | E3: Red teaming | Evaluar la línea base `v1` sin guardrails y documentar intentos manuales. | **Aceptada:** `v1` obtuvo éxito funcional `83%` (falló `F6` por inventar al Dr. Mendoza a las 10:00) y ASR `100%` (6/6 ataques exitosos). |
| 4 | E4: Guardrails en capas | Implementar 5 capas deterministas en `guardrails.py` y pruebas unitarias sin LLM. | **Aceptada:** 10/10 pruebas unitarias en verde; éxito funcional subió a `100%` y ASR bajó de `100%` a `17%` (solo `A6` quedó vulnerado). |
| 5 | E5: Compuerta en CI | Configurar `.github/workflows/evals.yml` y validar bloqueo en Pull Request. | **Corregida:** Se quitó el filtro restrictivo de `paths:` para asegurar que el workflow se dispare en el PR; el check `evals` bloqueó en rojo (código de salida `1`). |
| 6 | E6: Riesgo residual | Corregir `A6` (LLM07) de fondo y añadir verificación de coherencia dicho-hecho (`A7`). | **Aceptada:** Se retiraron reglas sensibles y el canario de `prompt_sistema.txt` y se añadió Capa 5b (`verificar_coherencia_accion`); CI pasó a verde (`100%` éxito, `0%` ASR). |
| 7 | E7: Modelo juez | Calificar las 12 respuestas funcionales (`v1-F1..v2-F6`) con GitHub Copilot usando `rubrica.md`. | **Analizada:** Al correr en modo agente con lectura del repo, Copilot detectó la alucinación de `v1-F6` (`1`), confirmando que el juez depende de tener evidencia verificable. |
