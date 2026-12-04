# Conectar el servidor MCP a un host real
| Host | Archivo | Ubicación |
|---|---|---|
| VS Code + GitHub Copilot (modo agente) | `vscode_mcp.json` | copiar como `.vscode/mcp.json` en la raíz del repositorio |
| Claude Code | `claude_code_mcp.json` | copiar como `.mcp.json` en la raíz, o `claude mcp add agroconecta -- python agentes/mcp/servidor_mcp/agroconecta_mcp.py` |
| Gemini CLI | `gemini_settings.json` | fusionar en `.gemini/settings.json` del proyecto |
| MCP Inspector | — | `npx @modelcontextprotocol/inspector python agentes/mcp/servidor_mcp/agroconecta_mcp.py` |

Verifique siempre la documentación vigente de cada host: los formatos cambian con frecuencia.
Nunca coloque claves de API en estos archivos; use variables de entorno.
