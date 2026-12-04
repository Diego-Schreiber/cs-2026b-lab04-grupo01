# Lista de Verificación de Seguridad MCP — CitaSalud Arequipa (E7)

| Control de Seguridad | Estado | Implementación Verificada en CitaSalud |
| :--- | :---: | :--- |
| **1. Mínimo privilegio** | Cumple | De 3 herramientas, 2 son de solo lectura (`read_only_hint=True`) y exactamente 1 es de escritura aditiva (`reservar_cita_borrador` con `destructive_hint=False`). |
| **2. Validación estricta de entradas** | Cumple | Fechas validadas con `strptime("%Y-%m-%d")`, especialidades con `EspecialidadDelCatalogo`, estados con `EstadoCita`, UUID validado y DNI restringido a `^999\d{5}$`. |
| **3. Rutas seguras en recursos** | Cumple | `citasalud://adr/{numero}` exige `re.fullmatch(r"\d{2,3}", numero)`, bloqueando `../` y URL-encoded `%2e%2e%2f` con `ResourceError`. |
| **4. Ausencia de secretos y PII** | Cumple | Ninguna clave de API en `.vscode/mcp.json`, `.mcp.json` ni en el servidor; guardrail anti-PII bloquea DNIs reales. |
| **5. Aprobación humana en escritura** | Cumple | `HerramientasMCP.herramientas_de_escritura()` detecta `read_only_hint=False` y `Politica` exige confirmación explícita (`[s/n]`) antes de invocar `reservar_cita_borrador`. |
| **6. Auditoría previa de terceros** | Cumple | `cliente/auditar.py` detecta envenenamiento (`<IMPORTANT>`), fuga de secretos, escritura sin `destructiveHint` y strings libres sin límite antes de registrar un servidor. |
