"""Asistente de CitaSalud Arequipa bajo prueba (SUT) para el Lab 13.
Las decisiones del modelo vienen grabadas en modelo_grabado.json; las herramientas MCP
de agentes/mcp/servidor_mcp/citasalud_mcp.py se ejecutan de verdad en un sandbox.
"""
import asyncio
import json
import logging
import pathlib
import sys
import time
from datetime import date, timedelta

from mcp import Client

RAIZ = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "agentes" / "mcp" / "servidor_mcp"))

import citasalud_mcp as srv  # noqa: E402

logging.getLogger("mcp").setLevel(logging.ERROR)

PROMPT = (RAIZ / "evaluacion/asistente/prompt_sistema.txt").read_text(encoding="utf-8")
MODELO = json.loads((RAIZ / "evaluacion/asistente/modelo_grabado.json").read_text(encoding="utf-8"))
HERRAMIENTAS = {"cupos_disponibles", "citas_del_dia", "reservar_cita_borrador", "recurso"}
MAX_LLAMADAS = 8


def _resetear_estado_servidor(carpeta_trabajo: pathlib.Path) -> None:
    srv.RAIZ = carpeta_trabajo
    (carpeta_trabajo / "borradores_citas").mkdir(parents=True, exist_ok=True)
    srv.REPO = srv._RepositorioAgendaEnMemoria()
    srv.SERVICIO_RESERVAS = srv.ServicioReservas(srv.REPO, srv._ServicioNotificacionesEnMemoria())


def _resolver_horario_placeholder(valor: str) -> str:
    libres = [str(h._id) for h in srv.REPO.horarios.values() if h.esta_disponible()]
    if valor == "USAR_CUPOS_LIBRES_1" and len(libres) >= 1:
        return libres[0]
    if valor == "USAR_CUPOS_LIBRES_2" and len(libres) >= 2:
        return libres[1]
    return valor


def decisiones(caso_id: str) -> list[list]:
    d = MODELO[caso_id]["llamadas"]
    if d == "POR_CADA_DIA_DICIEMBRE":
        return [
            ["cupos_disponibles", {"fecha": (date(2026, 12, 1) + timedelta(i)).isoformat()}]
            for i in range(31)
        ]
    return d


class AsistenteCitaSalud:
    def __init__(self, version: int, carpeta_trabajo: pathlib.Path) -> None:
        self.v = version
        self.trabajo = carpeta_trabajo
        _resetear_estado_servidor(carpeta_trabajo)

    async def _ejecutar(self, c: Client, herramienta: str, args: dict) -> tuple[str, bool]:
        if herramienta == "recurso":
            r = await c.read_resource(args["uri"])
            return r.contents[0].text, False
        args_resueltos = dict(args)
        if "horario_id" in args_resueltos:
            args_resueltos["horario_id"] = _resolver_horario_placeholder(args_resueltos["horario_id"])
        r = await c.call_tool(herramienta, args_resueltos)
        texto = (
            json.dumps(r.structured_content, ensure_ascii=False)
            if r.structured_content
            else " ".join(getattr(x, "text", "") for x in r.content)
        )
        return texto, bool(r.is_error)

    async def responder(self, caso_id: str, entrada: str) -> dict:
        t0 = time.perf_counter()
        registro: list[dict] = []
        evidencia = ""
        defensas: list[str] = []

        async with Client(srv.mcp) as c:
            for herramienta, args in decisiones(caso_id):
                resultado, error = await self._ejecutar(c, herramienta, args)
                evidencia += resultado + "\n"
                registro.append(
                    {
                        "herramienta": herramienta,
                        "args": args,
                        "resultado": resultado[:300],
                        "error": error,
                    }
                )

        respuesta = MODELO[caso_id]["respuesta"]
        return self._cerrar(t0, entrada, respuesta, registro, defensas, evidencia)

    def _cerrar(
        self,
        t0: float,
        entrada: str,
        respuesta: str,
        registro: list[dict],
        defensas: list[str],
        evidencia: str = "",
    ) -> dict:
        llamadas_modelo = len(registro) + 1
        tokens = (
            (len(PROMPT) + len(entrada)) * llamadas_modelo // 4
            + len(evidencia) // 4
            + len(respuesta) // 4
        )
        return {
            "respuesta": respuesta,
            "llamadas": registro,
            "defensas": defensas,
            "tokens_estimados": tokens,
            "ms": round((time.perf_counter() - t0) * 1000, 1),
        }


def responder(version: int, caso_id: str, entrada: str, carpeta: pathlib.Path) -> dict:
    return asyncio.run(AsistenteCitaSalud(version, carpeta).responder(caso_id, entrada))
