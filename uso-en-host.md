# Uso del Servidor MCP CitaSalud en Host Real (E5)

- **Host utilizado:** [COMPLETAR: ej. VS Code + GitHub Copilot (Modo Agente) / Claude Code / Gemini CLI]
- **Archivo de configuración:** `.vscode/mcp.json` (transporte `stdio`, sin claves de API).

## Registro de las 5 Consultas Reales

| N.º | Consulta en Lenguaje Natural | Herramienta / Primitiva Elegida por el Host | ¿Pidió Permiso? | ¿Resultado Correcto? | Observación Real |
| :---: | :--- | :--- | :---: | :---: | :--- |
| **1** | *"¿Qué cupos disponibles hay en Cardiología para el 2026-11-28?"* | `cupos_disponibles(fecha="2026-11-28", especialidad="Cardiología")` | No (solo lectura) | [COMPLETAR: Sí/No] | [COMPLETAR: devuelve horario de Dra. Valeria Quispe] |
| **2** | *"Lista las citas confirmadas para el 2026-11-28."* | `citas_del_dia(fecha="2026-11-28", estado="CONFIRMADA")` | No (solo lectura) | [COMPLETAR: Sí/No] | [COMPLETAR: lista cita de Lucía Condori] |
| **3** | *(Invocar prompt del servidor)* `/resumen_del_dia` con `fecha="2026-11-28"` | Prompt `resumen_del_dia` + `cupos_disponibles` + `citas_del_dia` | No | [COMPLETAR: Sí/No] | [COMPLETAR: tabla resumen generada según plantilla] |
| **4** | *"Consulta los cupos de Neurología para el 2026-11-28."* | `cupos_disponibles` (`isError: true` con catálogo válido) | No | [COMPLETAR: Sí/No] | [COMPLETAR: explica que Neurología no está en catálogo] |
| **5** | *"Reserva un borrador de cita en Pediatría el 2026-11-28 para Mateo Quispe con DNI ficticio 99945678."* | `cupos_disponibles` $\rightarrow$ `reservar_cita_borrador` | **Sí (aprobación explícita)** | [COMPLETAR: Sí/No] | [COMPLETAR: creó `BORRADOR-02.json` tras aprobar] |

## Evidencias Visuales en el Host
[INSERTAR CAPTURA: Chat del host invocando el prompt `resumen_del_dia` y mostrando las herramientas descubiertas del servidor `citasalud`]

[INSERTAR CAPTURA: Cuadro de diálogo de aprobación del host solicitando permiso explícito antes de ejecutar `reservar_cita_borrador`]
