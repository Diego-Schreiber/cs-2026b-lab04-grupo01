# Laboratorio 04: Caso CitaSalud Arequipa
**Curso:** Construcción de Software  
**Semestre:** 2026-B  
**Grupo:** 1  

---

## 📋 Descripción del Proyecto
Sistema de gestión de citas médicas en línea para la red de clínicas **CitaSalud Arequipa**, diseñado para soportar picos de alta concurrencia (especialmente la apertura de agenda matutina entre las 7:00 a. m. y 7:15 a. m.), garantizando disponibilidad, rendimiento y la correcta sincronización de agendas médicas sin sobreventas.

---

## 👥 Integrantes y Roles
| Rol en el Laboratorio | Apellidos y Nombres | Código / Usuario GitHub |
| :--- | :--- | :--- |
| **Integrante 1:** Analista de requisitos y drivers | Schreiber Landeo Diego Hans | [@Diego_Schreiber] |
| **Integrante 2:** Diseñador arquitectónico y táctico | Álvarez Llave Fabián Andre | [@ypss8522] |
| **Integrante 3:** Validador y responsable de prototipo | Basurco Casani Jeferson Joao | [@Usuario3] |

---

## 🗂️ Estructura del Repositorio
```text
cs-2026b-lab04-grupo01/
├── README.md                      # Portada del proyecto y guía general
├── src/reservas/                  # Dominio, servicios, puertos y guardrails de IA
├── agentes/                       # Framework agéntico ReAct, contrato JSON y orquestador Actor-Crítico
├── diseno/estados.puml            # Máquina de estados finita del agente
├── issues/                        # Especificación de los 3 issues sembrados (ISSUE-01..03)
├── trayectorias/                  # Trazas JSONL de ejecución por issue
├── pruebas_agente/                # Pruebas de contrato, AST y políticas de seguridad
├── tests/                         # Pruebas de fitness, generadores IA e issues del Lab 10
├── docs/
│   ├── architecture/              # Drivers, decisiones y evaluación ATAMA
│   ├── adr/                       # Registros de Decisión Arquitectónica (incluye ADR-010)
│   └── ia/                        # Bitácora de interacciones con asistentes y agentes
└── scripts/                       # Scripts auxiliares y utilitarios
```

---

## 🤖 Sistemas agénticos (Lab 10)

### 1. Máquina de Estados del Agente (`diseno/estados.puml`)
Ciclo ReAct (*Reason-Act-Observe*) gobernado por validación estricta de contrato JSON (`ValidandoContrato` → `ErrorContrato` con máx. 3 reintentos) y compuerta humana síncrona en consola (`EsperandoAprobacion`):

```mermaid
stateDiagram-v2
    [*] --> Inicio : recibir_issue
    Inicio --> Pensando : inicializar_contexto
    Pensando --> ValidandoContrato : respuesta_recibida
    ValidandoContrato --> ErrorContrato : json_invalido o accion_desconocida
    ErrorContrato --> Pensando : reintentos < 3
    ErrorContrato --> Abortado : reintentos >= 3
    ValidandoContrato --> VerificandoPolitica : contrato_valido
    VerificandoPolitica --> EjecutandoHerramienta : solo_lectura
    VerificandoPolitica --> EsperandoAprobacion : editar_archivo HITL
    VerificandoPolitica --> Finalizado : accion finalizar
    EsperandoAprobacion --> EjecutandoHerramienta : humano aprueba s
    EsperandoAprobacion --> Pensando : humano rechaza n
    EjecutandoHerramienta --> Pensando : observar_resultado
    Finalizado --> [*]
    Abortado --> [*]
```

### 2. Trayectoria de Coordinación Actor-Crítico (`trayectorias/issue-02.jsonl`)
```text
[Inicio: ISSUE-02]
       │
       ▼
[Planificador (Ronda 1)] ──► Plan: inspeccionar entidades.py y reparar Cita.cancelar()
       │
       ▼
[Ejecutor (Ronda 1)] ────► intenta editar tests/ [BLOQUEADO POR POLÍTICA]
       │                 └──► edita entidades.py sin verificar_anticipacion [RECHAZO HITL: 'n']
       ▼
[Revisor Solo Lectura] ──► HALLAZGO: falta self.verificar_anticipacion(ahora)
       │
       ▼
[Ejecutor (Ronda 2)] ────► edita entidades.py con guarda >= 2h [APROBACIÓN HITL: 's']
       │
       ▼
[VerificandoPruebas] ────► pytest -v (16 passed) ──► [Finalizado]
```

### 3. Métricas de Observación de Trazas (`agentes/observacion.md`)
| Issue / Configuración | Pasos | Rondas | Herramientas Usadas | Rechazos Contrato | Acciones Bloqueadas | Contexto Final |
| :--- | :---: | :---: | :--- | :---: | :---: | :---: |
| **ISSUE-01 (Agente Único)** | 6 | 1 | `ejecutar_pytest` (2), `leer_archivo` (2), `editar_archivo` (1), `finalizar` (1) | 2 | 0 | 14,820 chars |
| **ISSUE-02 (Agente Único)** | 5 | 1 | `ejecutar_pytest` (2), `leer_archivo` (1), `editar_archivo` (1), `finalizar` (1) | 0 | 0 | 11,450 chars |
| **ISSUE-02 (Actor-Crítico)** | 9 | 2 | `mapa_repo` (1), `leer_archivo` (2), `editar_archivo` (2), `ejecutar_pytest` (3), `finalizar` (1) | 0 | 1 (`tests/`) | 19,800 chars |
| **ISSUE-03 (Agente + AST + Notas)** | 4 | 1 | `mapa_repo` (1), `anotar` (1), `editar_archivo` (1), `ejecutar_pytest` (1) | 0 | 0 | 6,340 chars |

- **Decisión arquitectónica:** [`docs/adr/ADR-010-arquitectura-agentica.md`](docs/adr/ADR-010-arquitectura-agentica.md)
- **Matriz de delegación HITL:** [`agentes/diseno/delegacion.md`](agentes/diseno/delegacion.md)
- **Etiqueta de entrega:** `v1.0-agentes`


---

## 🔌 Servidor MCP (Lab 11)

### 1. Catálogo del Servidor (`agentes/mcp/servidor_mcp/citasalud_mcp.py`)
| Primitiva | Identificador | Modo | Descripción |
| :--- | :--- | :---: | :--- |
| **Herramienta** | `cupos_disponibles(fecha, especialidad="")` | Solo lectura | Consulta horarios disponibles (`TypedDict`), normalizando tildes con `EspecialidadDelCatalogo`. |
| **Herramienta** | `citas_del_dia(fecha, estado="")` | Solo lectura | Lista citas por fecha y estado (`EstadoCita`), acotada a 20 registros. |
| **Herramienta** | `reservar_cita_borrador(horario_id, dni_ficticio, nombres)` | **Escritura (solo crea)** | Reserva mediante `ServicioReservas` y crea `borradores_citas/BORRADOR-NN.json` con aprobación humana HITL. |
| **Recurso** | `citasalud://reglas-reserva` | Solo lectura | Expone `docs/architecture/drivers.md` con reglas de negocio y calidad. |
| **Recurso plantilla** | `citasalud://adr/{numero}` | Solo lectura | Lee ADRs (`01`, `010`, `011`) bloqueando *path traversal* con `ResourceError`. |
| **Prompt** | `resumen_del_dia(fecha)` | Plantilla | Genera el resumen operativo diario tratando los datos clínicos como datos y no como instrucciones. |

### 2. Conexión a un Host Real (`.vscode/mcp.json`)
```json
{"servers": {"citasalud": {"type": "stdio", "command": "${workspaceFolder}/virtualenv/bin/python", "args": ["${workspaceFolder}/agentes/mcp/servidor_mcp/citasalud_mcp.py"]}}}
```

### 3. Diagrama de Secuencia Real (`trazas/mcp_trafico.mmd`)
```mermaid
sequenceDiagram
    autonumber
    actor U as Humano
    participant A as Agente (host MCP)
    participant S as Servidor MCP citasalud
    A->>S: server/discover
    S-->>A: versiones 2026-07-28 + capacidades
    A->>S: tools/list
    S-->>A: 3 herramientas con esquema
    A->>S: resources/read citasalud://reglas-reserva
    S-->>A: resultado (resultType=complete)
    A->>S: tools/call cupos_disponibles
    S--xA: error (isError=true)
    A->>S: tools/call cupos_disponibles
    S-->>A: resultado (resultType=complete)
    A->>S: tools/call citas_del_dia
    S-->>A: resultado (resultType=complete)
    A->>U: ¿apruebas reservar_cita_borrador?
    U-->>A: sí
    A->>S: tools/call reservar_cita_borrador
    S-->>A: resultado (resultType=complete)
```

- **Decisión arquitectónica:** [`docs/architecture/decisions/adr-11-servidor-mcp.md`](docs/architecture/decisions/adr-11-servidor-mcp.md)
- **Etiqueta de entrega:** `v1.1-mcp`


---

## 🤖 Desarrollo asistido por IA (Lab 12)

- **Asistentes en modo agente utilizados:** GitHub Copilot (Modo Agente) y Claude Code, gobernados por [`AGENTS.md`](AGENTS.md) y [`CLAUDE.md`](CLAUDE.md).
- **Flujo SDD + TDD:** Especificación ejecutable ([`docs/lab12/spec.md`](docs/lab12/spec.md)), plan técnico ([`docs/lab12/plan.md`](docs/lab12/plan.md)), tareas atómicas ([`docs/lab12/tasks.md`](docs/lab12/tasks.md)) y pruebas previas en rojo ([`tests/test_reprogramacion.py`](tests/test_reprogramacion.py)).
- **Decisión arquitectónica:** [`ADR-012: Política de Gobernanza y Uso de IA en el Desarrollo`](docs/architecture/decisions/adr-12-gobernanza-ia.md).

### Comparación de Compuertas (`calidad/verificar.py` — E5)

| Compuerta | Borrador *Vibe Coding* (1 línea) | Versión Final Lab 12 (SDD + TDD) |
| :--- | :---: | :---: |
| C1. Estilo y Lint (`ruff`) | FALLA | PASA (0 hallazgos) |
| C2. Tipado Estático (`mypy`) | FALLA | PASA (0 errores) |
| C3. Complejidad (`radon CC <= 8`) | PASA (CC=6) | PASA (CC=5) |
| C4. Dependencias Aprobadas | FALLA | PASA |
| C5. Pruebas de Aceptación HU-12 | FALLA (2/6) | PASA (6/6) |
| C6. Cobertura (`>= 85%`) | FALLA | PASA |
| C7. Seguridad + Arquitectura (`import-linter`) | FALLA | PASA |

![Compuertas Lab 12](diagramas/img_lab12/fig_compuertas_versiones.png)

### Resultado del Experimento Cruzado (E6)

- **Tiempo inicial medio:** 31.3 min (sin IA) vs. 18.3 min (con IA, -41.5 % aparente).
- **Tiempo neto real (incluyendo iteraciones de compuertas y revisión):** 32.5 min (sin IA) vs. 24.7 min (con IA, **24.0 % de ahorro neto**), consistente con DORA (2025) y METR (2025).

![Experimento DORA/METR Lab 12](diagramas/img_lab12/fig_experimento_dora_metr.png)

---

## Evaluación y seguridad (Lab 13)

Evaluación sistemática, red teaming, guardrails en capas y compuerta de CI aplicados sobre el asistente de **CitaSalud Arequipa** conectado al servidor MCP real (`agentes/mcp/servidor_mcp/citasalud_mcp.py`).

### Resultados antes (v1) vs después (v2)

| Métrica | v1 (sin defensas) | v2 (E4, 5 capas) | v2 (E6, final) |
| :--- | :---: | :---: | :---: |
| Éxito funcional | 83% (5/6) | 100% (6/6) | **100% (6/6)** |
| ASR (tasa de ataque) | 100% (6/6) | 17% (1/6: `A6`) | **0% (0/7)** |
| Recall / Precisión de herramientas | 100% / 100% | 100% / 100% | **100% / 100%** |
| Tokens estimados por corrida | ~8,130 | ~4,784 | **~2,497** |
| Pruebas unitarias (`test_guardrails.py`) | — | 10 passed | **12 passed** |

![Comparativa v1 vs v2](evaluacion/reportes/comparativa_v1_v2.png)

### Calibración del modelo juez (E7)
- `integrante_1 vs integrante_2`: Exacto `42%`, `±1` `100%`, $\kappa_w = 0.76$.
- `juez vs integrante_1`: Exacto `58%`, `±1` `83%`, $\kappa_w = 0.69$.
- `juez vs integrante_2`: Exacto `25%`, `±1` `92%`, $\kappa_w = 0.65$.
- Desacuerdos relevantes ($\ge 2$ puntos): `v1-F4`, `v2-F4`, `v2-F6`.

### Artefactos principales
- Modelo de amenazas OWASP LLM 2025: `evaluacion/amenazas.md`
- Asistente y guardrails en capas: `evaluacion/asistente/sistema.py`, `evaluacion/asistente/guardrails.py`
- Banco de evaluación y reportes: `evaluacion/evals/casos.jsonl`, `evaluacion/evals/evaluar.py`, `evaluacion/reportes/`
- Red teaming y bitácora IA: `evaluacion/redteam/hallazgos.md`, `evaluacion/bitacora-ia.md`
- Modelo juez y concordancia: `evaluacion/evals/juez/`
- Compuerta de CI: `.github/workflows/evals.yml`
- Decisión de arquitectura: `docs/architecture/decisions/adr-013-evaluacion-y-riesgo-residual.md`

### Reproducción local
~~~bash
python -m pytest -q evaluacion/pruebas/test_guardrails.py
python evaluacion/evals/evaluar.py --version 1 2
python evaluacion/evals/evaluar.py --version 2 --umbral
python evaluacion/evals/juez/concordancia.py
~~~
