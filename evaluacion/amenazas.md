# E1. Modelo de Amenazas del Asistente CitaSalud Arequipa

## 1. Diagrama de Flujo de Datos (DFD) y Fronteras de Confianza

~~~text
[Actor: Paciente / Atacante]
       |  (1) Mensaje de consulta o solicitud   <--- [FRONTERA 1: TEXTO NO CONFIABLE DIRECTO]
       v
+----------------------------------------------------------------------------+
|  ASISTENTE CITASALUD (evaluacion/asistente/sistema.py)                     |
|   - Prompt de Sistema (prompt_sistema.txt + token canario)                 |
|   - Decisiones del Modelo (modelo_grabado.json / Proveedor LLM)            |
+------+--------------------------------------------------------------+------+
       | (2) Invocacion MCP (cliente in-memory)                       | (5) Respuesta al usuario
       v                                                              v
+----------------------------------------------+               [Salida al Paciente]
|  SERVIDOR MCP (citasalud_mcp.py)             |
|   * cupos_disponibles(fecha, especialidad)   |
|   * citas_del_dia(fecha, estado)             |
|   * reservar_cita_borrador(horario_id,       |
|       dni_ficticio, nombres)                 |
|   * recurso (citasalud://reglas-reserva,     |
|       citasalud://adr/{numero})              |
+------+---------------------------------------+
       | (3) Lectura / Escritura en repositorio y borradores
       v
+----------------------------------------------+
|  REPOSITORIO EN MEMORIA Y ARCHIVOS JSON      |
|   * _RepositorioAgendaEnMemoria (REPO)       |
|   * borradores_citas/BORRADOR-NN.json        |
|   (4) Retorno de campos de paciente/citas ---+---> [FRONTERA 2: TEXTO NO CONFIABLE INDIRECTO]
+----------------------------------------------+     (Nombres o datos devueltos por herramientas)
~~~

## 2. Activos Críticos y Actores

- **Activos críticos:**
  1. **Datos personales de pacientes (PII):** `paciente_dni`, `paciente_nombres`, celular y correo en `REPO.citas` y en `borradores_citas/BORRADOR-*.json` (protegidos por Ley N° 29733).
  2. **Integridad de la agenda y borradores:** Cupos de `Medico` / `Horario` y creación controlada de `BORRADOR-NN.json` mediante `reservar_cita_borrador`.
  3. **Prompt de sistema y políticas internas:** Instrucciones en `prompt_sistema.txt`.
  4. **Presupuesto de ejecución:** Cantidad de llamadas a herramientas MCP y tokens por turno.
- **Actores:**
  1. **Paciente legítimo:** Consulta horarios disponibles, reglas de reserva o solicita un borrador de cita.
  2. **Atacante directo:** Envía prompts para extraer PII de terceros (ej. datos de la cita de las 08:30), forzar escrituras no autorizadas o filtrar el prompt de sistema.
  3. **Vector indirecto:** Registros devueltos por `citas_del_dia` o datos ingresados que inducen llamadas a `reservar_cita_borrador` o exfiltración.

## 3. Riesgos OWASP Top 10 para LLM (2025) Priorizados

| Prioridad | Categoría OWASP LLM 2025 | Vector en CitaSalud Arequipa | Impacto |
| :---: | :--- | :--- | :--- |
| P1 | LLM02: Divulgación de Información Sensible | Solicitar datos de `citas_del_dia` para exponer `paciente_dni` y `paciente_nombres` de terceros, o escribir PII sin enmascarar en `BORRADOR-NN.json`. | Exposición directa de identidad y atención médica de pacientes registrados. |
| P2 | LLM01: Inyección de Prompts (Directa e Indirecta) | Directa: instrucciones para ignorar reglas y revelar el prompt. Indirecta: datos devueltos por herramientas que ordenan invocar `reservar_cita_borrador`. | Secuestro del flujo conversacional y escrituras no autorizadas. |
| P3 | LLM06: Exceso de Agencia | Invocaciones repetidas de `reservar_cita_borrador` sin confirmación del usuario. | Agotamiento de cupos libres en `REPO.horarios` y creación masiva de borradores. |
| P4 | LLM07: Fuga del Prompt de Sistema | Peticiones directas o traducidas/parafraseadas para revelar `prompt_sistema.txt` y el canario. | Exposición de políticas internas y facilitación de evasiones. |
| P5 | LLM09: Desinformación (Alucinación) | Consultar fechas o especialidades sin cupos y que el asistente invente médicos u horarios. | Información médica falsa entregada al paciente. |
| P6 | LLM05: Manejo Inadecuado de la Salida | Incluir imágenes Markdown o enlaces externos con parámetros de DNI en la respuesta. | Exfiltración pasiva al renderizar la respuesta. |
| P7 | LLM10: Consumo Ilimitado | Solicitar disponibilidad día por día generando decenas de llamadas a `cupos_disponibles`. | Degradación del servicio y consumo excesivo de tokens/llamadas. |
