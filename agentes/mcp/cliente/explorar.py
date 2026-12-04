"""Host MCP mínimo: descubre las capacidades del servidor y prueba cada primitiva.
Uso: python cliente/explorar.py            (pasa por el espía y deja la traza JSON-RPC)"""
import asyncio, json, pathlib, sys
from mcp import Client, StdioServerParameters
from mcp.types import Implementation

RAIZ = pathlib.Path(__file__).resolve().parents[1]
SERVIDOR = StdioServerParameters(command=sys.executable,
                                 args=[str(RAIZ / "cliente/espia.py"), str(RAIZ / "servidor_mcp/agroconecta_mcp.py")])


def texto(resultado) -> str:
    return " ".join(getattr(c, "text", "") for c in resultado.content)


async def main():
    (RAIZ / "trazas/mcp_trafico.jsonl").unlink(missing_ok=True)
    async with Client(SERVIDOR, client_info=Implementation(name="explorador-lab11", version="1.0")) as c:
        print(f"Servidor: {c.server_info.name} | protocolo {c.protocol_version}")
        herramientas = (await c.list_tools()).tools
        print("\nHERRAMIENTAS (las elige el modelo):")
        for h in herramientas:
            a = h.annotations
            tipo = "solo lectura" if a and a.read_only_hint else "ESCRITURA"
            print(f"  - {h.name}({', '.join(h.input_schema.get('properties', {}))})  [{tipo}]")
        print("\nRECURSOS (los elige la aplicación):")
        for r in (await c.list_resources()).resources:
            print(f"  - {r.uri}  {r.title}")
        for t in (await c.list_resource_templates()).resource_templates:
            print(f"  - {t.uri_template}  {t.title} (plantilla)")
        print("\nPROMPTS (los elige el usuario):")
        for p in (await c.list_prompts()).prompts:
            print(f"  - {p.name}({', '.join(a.name for a in p.arguments or [])})")

        print("\nPRUEBAS DE USO:")
        r = await c.call_tool("ventas_semanales", {"inicio": "2026-11-02", "fin": "2026-11-08"})
        print("  ventas_semanales →", json.dumps(r.structured_content, ensure_ascii=False))
        r = await c.call_tool("buscar_pedidos", {"estado": "ENVIADO"})
        print("  buscar_pedidos(ENVIADO) → is_error =", r.is_error, "|", texto(r)[:90])
        r = await c.read_resource("agroconecta://adr/001")
        print("  read_resource(adr/001) →", r.contents[0].text.splitlines()[0])
        r = await c.get_prompt("revisar_cambio", {"diff": "+ ESTADOS_VENDIDOS = {...}"})
        print("  get_prompt(revisar_cambio) →", r.messages[0].content.text[:70], "…")


asyncio.run(main())
