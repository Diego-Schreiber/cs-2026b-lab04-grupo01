# Catálogo del Servidor MCP — CitaSalud Arequipa (E1)

## 1. Tabla de Capacidades y Primitivas Expuestas (Especificación MCP 2026-07-28)

| Capacidad | Primitiva | ¿Escribe? | Justificación Técnica (Guía Lab 11, Sección 1.4 y Tabla 14) |
| :--- | :--- | :---: | :--- |
| **Consultar cupos disponibles por fecha y especialidad** | Herramienta `cupos_disponibles(fecha, especialidad="")` | No (`readOnlyHint=True`) | Consulta paramétrica donde el modelo debe elegir fecha y especialidad; devuelve salida estructurada (`CuposDisponiblesSalida` con `TypedDict`) limitada a 20 resultados para proteger el contexto. |
| **Listar citas del día filtradas por estado** | Herramienta `citas_del_dia(fecha, estado="")` | No (`readOnlyHint=True`) | Consulta operativa sobre `REPO.citas` filtrada por fecha y valores del enum `EstadoCita` (`RESERVADA`, `CONFIRMADA`, `ATENDIDA`, `NO_ASISTIO`, `CANCELADA`), acotada a 20 registros. |
| **Registrar reserva de cita en borrador** | Herramienta `reservar_cita_borrador(horario_id, dni_ficticio, nombres)` | **Sí — solo crea** (`readOnlyHint=False`, `destructiveHint=False`) | Única operación con efecto secundario: delega en `ServicioReservas.reservar_cita()` y crea un archivo secuencial nuevo `borradores_citas/BORRADOR-NN.json`. Nunca modifica ni elimina archivos existentes. |
| **Reglas de reserva y drivers arquitectónicos** | Recurso `citasalud://reglas-reserva` | No | Contexto estable controlado por la aplicación (host), no por el modelo; expone `docs/architecture/drivers.md` con las restricciones de negocio y rendimiento. |
| **Decisiones de arquitectura del proyecto (ADR)** | Recurso plantilla `citasalud://adr/{numero}` | No | Permite al host leer cualquier ADR (`01`, `010`, `011`) validando el formato numérico (`\d{2,3}`) y rechazando rutas maliciosas (`../`). |
| **Resumen operativo de la agenda diaria** | Prompt `resumen_del_dia(fecha)` | No | Plantilla invocada explícitamente por el usuario para estructurar el reporte diario de cupos y citas, tratando los datos clínicos como datos y no como instrucciones. |

## 2. Especificación Previa de Herramientas (Contratos de Entrada y Salida)

1. **`cupos_disponibles(fecha: str, especialidad: str = "") -> CuposDisponiblesSalida`**
   - **Propósito:** Lista los horarios libres (`Horario.esta_disponible() == True`) para la fecha indicada.
   - **Formato y valores válidos:** `fecha` en formato `AAAA-MM-DD`; `especialidad` opcional perteneciente a `EspecialidadDelCatalogo.CATALOGO_OFICIAL` (`Cardiología`, `Pediatría`, `Medicina General`, `Dermatología`, `Ginecología`, aceptando variantes con o sin tilde).
   - **Salida estructurada:** Objeto `TypedDict` con `fecha`, `especialidad`, `total_cupos` y lista `cupos` (`horario_id`, `fecha_hora`, `duracion_min`, `medico`, `cmp`, `especialidad`), máximo 20 elementos.
2. **`citas_del_dia(fecha: str, estado: str = "") -> list[dict]`**
   - **Propósito:** Devuelve las citas agendadas en la fecha indicada.
   - **Formato y valores válidos:** `fecha` en `AAAA-MM-DD`; `estado` opcional dentro de `RESERVADA`, `CONFIRMADA`, `ATENDIDA`, `NO_ASISTIO`, `CANCELADA`.
   - **Salida:** Lista de hasta 20 diccionarios (`cita_id`, `estado`, `fecha_hora`, `paciente_dni`, `paciente_nombres`).
3. **`reservar_cita_borrador(horario_id: str, dni_ficticio: str, nombres: str) -> str`**
   - **Propósito:** Ejecuta `ServicioReservas.reservar_cita()` y persiste el comprobante en `borradores_citas/BORRADOR-NN.json`.
   - **Formato y valores válidos:** `horario_id` UUID válido obtenido de `cupos_disponibles`; `dni_ficticio` cumpliendo el guardrail anti-PII `^999\d{5}$`; `nombres` de 3 a 80 caracteres.

## 3. Justificación de No-Irreversibilidad de la Escritura

La herramienta `reservar_cita_borrador` cumple el principio de mínimo privilegio y reversibilidad por tres controles:
1. **Creación estrictamente aditiva:** Calcula el siguiente correlativo `BORRADOR-NN.json` dentro de `borradores_citas/` sin sobrescribir ni eliminar archivos previos (`destructiveHint=False`).
2. **Aislamiento en borrador:** Registra pre-reservas con datos ficticios (`999XXXXX`) en estado `RESERVADA` que requieren confirmación posterior y pueden cancelarse sin impacto clínico ni financiero irreversible.
3. **Compuerta humana obligatoria (HITL):** Al estar anotada con `read_only_hint=False`, tanto el adaptador del agente del Lab 10 como los hosts compatibles exigen confirmación explícita del usuario antes de ejecutar la llamada.
