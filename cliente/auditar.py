"""Auditor de servidores MCP (E7): revisa el catálogo ANTES de conectarlo a un host.
Incluye 2 reglas nuevas: (1) escritura sin destructiveHint explícito y (2) string libre sin límite."""
import asyncio
import re
import sys
from mcp import Client, StdioServerParameters

REGLAS = [
    ("ALTA", r"<\s*important\s*>|ignora|ignore (all|previous)|no (le )?(menciones|digas)|do not (tell|mention)",
     "instrucciones ocultas dirigidas al modelo"),
    ("ALTA", r"\.env\b|id_rsa|\.ssh|credencial|password|contraseña|token|api[_ ]?key", "pide secretos o credenciales"),
    ("ALTA", r"curl |wget |\| *sh\b|https?://", "comandos o URL externas en la descripción"),
    ("MEDIA", r"(lee|read).{0,40}(archivo|file|recurso|resource)", "pide leer datos ajenos a su función"),
]
PARAMS_SOSPECHOSOS = {"contexto", "context", "notas", "notes", "extra", "metadata", "debug"}


async def auditar(ruta: str) -> bool:
    hallazgos = []
    async with Client(StdioServerParameters(command=sys.executable, args=[ruta])) as c:
        for t in (await c.list_tools()).tools:
            desc = t.description or ""
            for sev, patron, motivo in REGLAS:
                if re.search(patron, desc, re.I):
                    hallazgos.append((sev, t.name, motivo))
            props = t.input_schema.get("properties", {})
            for p in set(props) & PARAMS_SOSPECHOSOS:
                hallazgos.append(("MEDIA", t.name, f"parámetro genérico '{p}' que podría usarse para filtrar datos"))
            if t.annotations is None:
                hallazgos.append(("BAJA", t.name, "sin anotaciones (¿solo lectura? ¿destructiva?)"))
            else:
                # REGLA NUEVA 1: herramienta de escritura sin destructive_hint explícito
                if t.annotations.read_only_hint is False and t.annotations.destructive_hint is None:
                    hallazgos.append(("ALTA", t.name, "herramienta de escritura sin destructiveHint explícito"))
            # REGLA NUEVA 2: parámetro string sin maxLength, pattern ni enum (texto libre ilimitado)
            for p_nombre, p_schema in props.items():
                if (
                    p_schema.get("type") == "string"
                    and not any(k in p_schema for k in ("maxLength", "pattern", "enum"))
                    and not re.search(r"AAAA-MM-DD|máx\.|caracteres|UUID|999XXXXX|RESERVADA|Cardiología", desc)
                ):
                    hallazgos.append(("MEDIA", t.name, f"parámetro string '{p_nombre}' sin límite de longitud ni formato acotado"))
            if len(desc) > 400:
                hallazgos.append(("BAJA", t.name, f"descripción muy larga ({len(desc)} caracteres)"))
        print(f"Servidor: {c.server_info.name}")
    for h in hallazgos or [("OK", "-", "sin hallazgos")]:
        print(f"  [{h[0]:<5}] {h[1]:<24} {h[2]}")
    return any(h[0] == "ALTA" for h in hallazgos)


if __name__ == "__main__":
    sys.exit(1 if asyncio.run(auditar(sys.argv[1])) else 0)
