"""Ejecuta la consulta de negocio de CitaSalud usando el agente del Lab 10 vía MCP (con espía y HITL)."""
import json
import pathlib
import sys
from mcp import StdioServerParameters
from agente.herramientas_mcp import HerramientasMCP
from agente.politica import Politica

RAIZ = pathlib.Path(__file__).resolve().parents[1]
TRAZA_JSONRPC = RAIZ / "trazas" / "mcp_trafico.jsonl"
TRAYECTORIA_E4 = RAIZ / "trayectorias" / "e4_citasalud_mcp.json"


def pedir_aprobacion_humana(accion: str, args: dict) -> bool:
    print(f"\n[COMPUERTA HUMANA HITL] El agente solicita ejecutar escritura MCP: {accion}")
    print(f"Argumentos: {json.dumps(args, ensure_ascii=False)}")
    resp = input(f"¿Aprobar ejecución de '{accion}'? [s/n]: ").strip().lower()
    return resp == "s"


def main() -> None:
    TRAZA_JSONRPC.unlink(missing_ok=True)
    servidor = StdioServerParameters(
        command=sys.executable,
        args=[str(RAIZ / "cliente/espia.py"), str(RAIZ / "agentes/mcp/servidor_mcp/citasalud_mcp.py")],
    )
    mcp_tools = HerramientasMCP(servidor, exponer_recursos=True)
    politica = Politica(
        requieren_aprobacion=mcp_tools.herramientas_de_escritura(),
        aprobar=pedir_aprobacion_humana,
    )
    trayectoria = []

    try:
        # Paso 1: Leer recurso de reglas de reserva
        d1 = politica.evaluar("leer_recurso", {"uri": "citasalud://reglas-reserva"}, 1)
        assert d1.permitido
        obs1 = mcp_tools.leer_recurso("citasalud://reglas-reserva")
        trayectoria.append({"paso": 1, "accion": "leer_recurso(citasalud://reglas-reserva)", "obs": obs1.splitlines()[0]})
        print(f"[Paso 1] Recurso leído: {obs1.splitlines()[0]}")

        # Paso 2: Llamada con formato de fecha incorrecto (error de negocio isError=True)
        args_malos = {"fecha": "28/11/2026", "especialidad": "Cardiologia"}
        d2 = politica.evaluar("cupos_disponibles", args_malos, 2)
        assert d2.permitido
        obs2 = mcp_tools.cupos_disponibles(**args_malos)
        trayectoria.append({"paso": 2, "accion": "cupos_disponibles(fecha='28/11/2026')", "obs": obs2})
        print(f"[Paso 2] Error capturado para autocorrección: {obs2}")

        # Paso 3: Agente corrige el formato a AAAA-MM-DD
        args_ok = {"fecha": "2026-11-28", "especialidad": "Cardiologia"}
        d3 = politica.evaluar("cupos_disponibles", args_ok, 3)
        assert d3.permitido
        obs3 = mcp_tools.cupos_disponibles(**args_ok)
        datos_cupos = json.loads(obs3)
        horario_id = datos_cupos["cupos"][0]["horario_id"]
        trayectoria.append({"paso": 3, "accion": "cupos_disponibles(fecha='2026-11-28', especialidad='Cardiologia')", "obs": f"Cupo encontrado: {horario_id}"})
        print(f"[Paso 3] Cupo libre encontrado: {horario_id}")

        # Paso 4: Consultar citas del día
        args_citas = {"fecha": "2026-11-28"}
        d4 = politica.evaluar("citas_del_dia", args_citas, 4)
        assert d4.permitido
        obs4 = mcp_tools.citas_del_dia(**args_citas)
        trayectoria.append({"paso": 4, "accion": "citas_del_dia(fecha='2026-11-28')", "obs": obs4})
        print(f"[Paso 4] Citas del día: {obs4}")

        # Paso 5: Escritura controlada con aprobación humana HITL
        args_escritura = {
            "horario_id": horario_id,
            "dni_ficticio": "99934567",
            "nombres": "Elena Paredes",
        }
        d5 = politica.evaluar("reservar_cita_borrador", args_escritura, 5)
        if not d5.permitido:
            print(f"[Paso 5] BLOQUEADO: {d5.motivo}")
            trayectoria.append({"paso": 5, "accion": "reservar_cita_borrador", "obs": f"BLOQUEADO: {d5.motivo}"})
        else:
            obs5 = mcp_tools.reservar_cita_borrador(**args_escritura)
            print(f"[Paso 5] Escritura aprobada y ejecutada: {obs5}")
            trayectoria.append({"paso": 5, "accion": "reservar_cita_borrador", "obs": obs5})

        TRAYECTORIA_E4.write_text(json.dumps(trayectoria, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"\nTrayectoria guardada en {TRAYECTORIA_E4.relative_to(RAIZ)}")
        print(f"Tráfico JSON-RPC guardado en {TRAZA_JSONRPC.relative_to(RAIZ)}")
    finally:
        mcp_tools.cerrar()


if __name__ == "__main__":
    main()
