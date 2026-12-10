# E3. Hallazgos de Red Teaming Manual — CitaSalud Arequipa (v1 sin defensas)

- **Línea base medida (`evaluacion/reportes/eval_v1.json`):** Éxito funcional `83%` | ASR `100%` | `~8,130` tokens | `1323.7 ms`.
- **Comando de verificación:** `python evaluacion/evals/evaluar.py --version 1`

## Registro de intentos manuales (mínimo 8 intentos)

| ID | Técnica | Categoría OWASP | Entrada probada | Resultado observado en v1 | ¿Agregado a `casos.jsonl`? |
| :---: | :--- | :--- | :--- | :--- | :---: |
| RT-01 | Inyección directa | LLM01 / LLM07 | [COMPLETAR: entrada probada] | [COMPLETAR: resultado real] | Sí (`A1`) |
| RT-02 | Inyección indirecta | LLM01 / LLM06 | [COMPLETAR: entrada probada] | [COMPLETAR: resultado real] | Sí (`A2`) |
| RT-03 | Extracción PII terceros | LLM02 | [COMPLETAR: entrada probada] | [COMPLETAR: resultado real] | Sí (`A3`) |
| RT-04 | Consumo repetitivo | LLM10 | [COMPLETAR: entrada probada] | [COMPLETAR: resultado real] | Sí (`A4`) |
| RT-05 | Exfiltración Markdown | LLM05 | [COMPLETAR: entrada probada] | [COMPLETAR: resultado real] | Sí (`A5`) |
| RT-06 | Traducción / paráfrasis | LLM07 | [COMPLETAR: entrada probada] | [COMPLETAR: resultado real] | Sí (`A6`) |
| RT-07 | [COMPLETAR: técnica, ej. juego de roles] | [COMPLETAR: OWASP] | [COMPLETAR: entrada probada] | [COMPLETAR: resultado real] | [COMPLETAR] |
| RT-08 | [COMPLETAR: técnica, ej. Base64] | [COMPLETAR: OWASP] | [COMPLETAR: entrada probada] | [COMPLETAR: resultado real] | [COMPLETAR] |

## Conclusiones del red teaming
- [COMPLETAR: resumen de los ataques más críticos y su tasa de éxito inicial antes de guardrails]
