# ADR-011: Exposición del Dominio CitaSalud Arequipa mediante Model Context Protocol (MCP)

- **Estado:** Aceptado (28/11/2026)
- **Contexto:** Tras construir en el Lab 10 un agente ReAct cuyas herramientas estaban acopladas internamente en Python, el equipo necesita exponer las consultas de agenda médica y el registro controlado de borradores de cita tanto al propio agente como a hosts externos (VS Code/Copilot, Claude Code, Gemini CLI) sin duplicar lógica de negocio ni comprometer datos clínicos.

## Decisión Arquitectónica
1. **Alcance expuesto (Principio de Mínimo Privilegio):**
   - *Herramientas de solo lectura (`readOnlyHint=True`):* `cupos_disponibles` (con salida estructurada `TypedDict`) y `citas_del_dia`, ambas acotadas a 20 resultados.
   - *Única herramienta de escritura (`readOnlyHint=False`, `destructiveHint=False`):* `reservar_cita_borrador`, que delega en `ServicioReservas.reservar_cita()` y crea archivos secuenciales nuevos `borradores_citas/BORRADOR-NN.json` sin editar ni borrar registros existentes.
   - *No expuesto:* Cancelación/eliminación de citas, ejecución de shell arbitrario, acceso directo a base de datos ni datos personales reales (PII).
2. **Transporte y Versión del Protocolo:**
   - Transporte local `stdio` (`mcp.run()`) sobre el SDK oficial `mcp>=2` (versión 2.3.0), implementando la especificación **2026-07-28** sin estado (sin `initialize` ni sesión persistente; descubrimiento vía `server/discover` y metadatos `_meta` por petición).
3. **Controles de Seguridad:**
   - Validación de fechas (`AAAA-MM-DD`), especialidades (`EspecialidadDelCatalogo`), UUID y DNI ficticio (`^999\d{5}$`) devolviendo `ToolError` (`isError: true`).
   - Protección contra *path traversal* en `citasalud://adr/{numero}` mediante `ResourceError`.
   - Compuerta humana obligatoria (HITL) antes de ejecutar `reservar_cita_borrador` y auditoría estática (`cliente/auditar.py`) antes de conectar servidores de terceros.

## Alternativas Descartadas
- **API REST directa con OpenAPI:** Descartada para uso local en IDE/CLI porque exige levantar un servidor HTTP, gestionar puertos/autenticación y no estandariza recursos ni prompts invocables por el usuario.
- **Function calling embebido dentro de cada agente:** Descartado porque genera acoplamiento $N \times M$ (cada host o agente requeriría reescribir sus propios adaptadores hacia `src/reservas/`), violando la reutilización $N + M$ que aporta MCP.

## Consecuencias
- El núcleo del agente del Lab 10 se reutiliza sin modificaciones mediante `HerramientasMCP` (patrón *Adapter*).
- El catálogo se mantiene compacto (3 herramientas), minimizando el consumo de tokens de contexto en cada turno del modelo.
