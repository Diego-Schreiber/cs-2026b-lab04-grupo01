import json
import sys
from pathlib import Path


def renderizar_traza(ruta_jsonl: str) -> None:
    lineas = Path(ruta_jsonl).read_text(encoding="utf-8").strip().splitlines()
    print(f"=== Diagrama de Trayectoria: {ruta_jsonl} ===")
    for idx, linea in enumerate(lineas, 1):
        paso = json.loads(linea)
        etiqueta = paso.get("accion") or paso.get("rol") or paso.get("estado")
        estado = paso.get("estado", "OK")
        print(f"  [{idx}] ({estado}) -> {etiqueta}")
        if idx < len(lineas):
            print("       │")
            print("       ▼")


if __name__ == "__main__":
    renderizar_traza(sys.argv[1] if len(sys.argv) > 1 else "trayectorias/issue-02.jsonl")
