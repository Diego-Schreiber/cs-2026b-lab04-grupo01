"""Analiza trazas/mcp_trafico.jsonl (E6): genera diagrama Mermaid (.mmd) y calcula mensajes,
bytes, latencia por método y costo de contexto (tokens ≈ caracteres / 4) antes y después de optimizar."""
import asyncio
import collections
import json
import pathlib
import sys
from mcp import Client

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "agentes/mcp/servidor_mcp"))
import citasalud_mcp as srv  # noqa: E402

RAIZ = pathlib.Path(__file__).resolve().parents[1]
TRAZA = RAIZ / "trazas" / "mcp_trafico.jsonl"
SALIDA_MMD = RAIZ / "trazas" / "mcp_trafico.mmd"


def cargar(archivo: pathlib.Path = TRAZA) -> list[dict]:
    if not archivo.exists():
        raise FileNotFoundError(f"No existe {archivo}. Ejecute primero: PYTHONPATH=. python -m agente.ejecutar_e4_mcp")
    return [json.loads(l) for l in archivo.open(encoding="utf-8")]


def a_mermaid(eventos: list[dict], aprobar=("reservar_cita_borrador",)) -> str:
    l = [
        "sequenceDiagram",
        "    autonumber",
        "    actor U as Humano",
        "    participant A as Agente (host MCP)",
        "    participant S as Servidor MCP citasalud",
    ]
    pendientes = {}
    for e in eventos:
        m = e["msg"]
        if e["dir"] == "host->servidor" and "method" in m:
            nombre = (m.get("params") or {}).get("name") or (m.get("params") or {}).get("uri") or ""
            if nombre in aprobar:
                l.append(f"    A->>U: ¿apruebas {nombre}?")
                l.append("    U-->>A: sí")
            pendientes[m.get("id")] = m["method"]
            l.append(f"    A->>S: {m['method']} {nombre}".rstrip())
        elif e["dir"] == "servidor->host" and "id" in m:
            r = m.get("result", {})
            if "error" in m or r.get("isError"):
                l.append("    S--xA: error (isError=true)")
            elif pendientes.get(m["id"]) == "server/discover":
                l.append(f"    S-->>A: versiones {', '.join(r.get('supportedVersions', []))} + capacidades")
            elif "tools" in r:
                l.append(f"    S-->>A: {len(r['tools'])} herramientas con esquema")
            else:
                l.append("    S-->>A: resultado (resultType=complete)")
    return "\n".join(l)


def metricas_trafico(eventos: list[dict]) -> dict:
    envios = {e["msg"]["id"]: e for e in eventos if e["dir"] == "host->servidor" and "id" in e["msg"]}
    lat = collections.defaultdict(list)
    errores = 0
    for e in eventos:
        m = e["msg"]
        if e["dir"] == "servidor->host" and m.get("id") in envios:
            ida = envios[m["id"]]
            lat[ida["msg"]["method"]].append(round((e["t"] - ida["t"]) * 1000, 1))
            errores += bool(m.get("result", {}).get("isError") or "error" in m)
    lat_media = {k: round(sum(v) / len(v), 2) for k, v in lat.items()}
    return {
        "mensajes": len(eventos),
        "errores": errores,
        "bytes": sum(len(json.dumps(e["msg"], ensure_ascii=False)) for e in eventos),
        "latencia_ms": dict(lat),
        "latencia_media_ms": lat_media,
    }


async def medir_tokens_catalogo() -> dict:
    async with Client(srv.mcp) as c:
        tools = (await c.list_tools()).tools
    detalle = {}
    for t in tools:
        blob = json.dumps({"name": t.name, "description": t.description, "inputSchema": t.input_schema}, ensure_ascii=False)
        detalle[t.name] = {"caracteres": len(blob), "tokens_aprox": round(len(blob) / 4)}
    total_chars = sum(v["caracteres"] for v in detalle.values())
    return {"total_caracteres": total_chars, "total_tokens_aprox": round(total_chars / 4), "por_herramienta": detalle}


if __name__ == "__main__":
    ev = cargar()
    SALIDA_MMD.write_text(a_mermaid(ev), encoding="utf-8")
    salida = {
        "trafico": metricas_trafico(ev),
        "catalogo_tokens": asyncio.run(medir_tokens_catalogo()),
    }
    (RAIZ / "trazas" / "metricas_e6.json").write_text(json.dumps(salida, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(salida, ensure_ascii=False, indent=2))
