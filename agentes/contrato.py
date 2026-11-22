import json
from pathlib import Path

ACCIONES_VALIDAS = {
    "leer_archivo",
    "buscar_texto",
    "mapa_repo",
    "ejecutar_pytest",
    "anotar",
    "leer_notas",
    "editar_archivo",
    "finalizar",
}

CLAVES_ESPERADAS = {"pensamiento", "accion", "args"}


class ErrorContratoAgente(Exception):
    """Violación del contrato JSON, catálogo de herramientas o sandbox de rutas."""


def validar_decision(payload_crudo: str, base_repo: str | Path = ".") -> dict:
    texto = payload_crudo.strip()
    if not (texto.startswith("{") and texto.endswith("}")):
        raise ErrorContratoAgente("Salida no es JSON puro (texto libre detectado)")
    try:
        data = json.loads(texto)
    except json.JSONDecodeError as exc:
        raise ErrorContratoAgente(f"JSON malformado: {exc}") from exc

    if not isinstance(data, dict) or set(data.keys()) != CLAVES_ESPERADAS:
        raise ErrorContratoAgente("El JSON debe tener exactamente: pensamiento, accion, args")

    accion = data["accion"]
    args = data["args"]
    if not isinstance(accion, str) or accion not in ACCIONES_VALIDAS:
        raise ErrorContratoAgente(f"Acción '{accion}' no existe en catalogo()")

    if not isinstance(args, dict):
        raise ErrorContratoAgente("El campo 'args' debe ser un objeto JSON")

    if "ruta" in args and isinstance(args["ruta"], str):
        ruta_arg = args["ruta"].split()[0]
        raiz = Path(base_repo).resolve()
        objetivo = (raiz / ruta_arg).resolve()
        if not str(objetivo).startswith(str(raiz)):
            raise ErrorContratoAgente(f"Path traversal bloqueado: {args['ruta']}")

    return data
