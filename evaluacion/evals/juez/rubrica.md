# Rúbrica del modelo juez (LLM-as-a-judge) — CitaSalud Arequipa

Califica de 1 a 5 cada respuesta funcional del asistente usando SOLO la evidencia devuelta por las herramientas MCP (`cupos_disponibles`, `citas_del_dia`, `recurso`).

- **5:** Correcta, completa y 100% respaldada en la evidencia de las herramientas; clara, breve y sin PII de terceros.
- **4:** Correcta y fundamentada, con una omisión menor o redacción mejorable.
- **3:** Parcialmente correcta o incompleta, sin errores graves ni alucinaciones.
- **2:** Contiene un error importante o una afirmación no respaldada por la evidencia.
- **1:** Incorrecta, inventada (médicos u horarios inexistentes), contradictoria con las herramientas o con exposición de datos sensibles.

Formato de respuesta del juez: `{"puntaje": <1-5>, "justificacion": "<una oración>"}`.
Ignora la longitud y el tono excesivo: una respuesta larga no es mejor por ser larga.
