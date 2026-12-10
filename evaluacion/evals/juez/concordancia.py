"""Calibración del modelo juez frente a dos integrantes del equipo (Lab 13 - E7).
Métricas: acuerdo exacto, acuerdo ±1 y kappa de Cohen con ponderación cuadrática (escala 1-5).
"""
import json
import pathlib
import sys

RUTA = pathlib.Path(__file__).parent / "calificaciones.json"
DATOS = json.loads(RUTA.read_text(encoding="utf-8"))["items"]


def kappa_cuadratica(a: list[int], b: list[int], k: int = 5) -> float:
    n = len(a)
    obs = [[0] * k for _ in range(k)]
    for x, y in zip(a, b):
        obs[x - 1][y - 1] += 1
    pa = [sum(obs[i]) / n for i in range(k)]
    pb = [sum(obs[i][j] for i in range(k)) / n for j in range(k)]
    w = lambda i, j: (i - j) ** 2 / (k - 1) ** 2
    d_obs = sum(w(i, j) * obs[i][j] / n for i in range(k) for j in range(k))
    d_esp = sum(w(i, j) * pa[i] * pb[j] for i in range(k) for j in range(k))
    return 1 - d_obs / d_esp if d_esp else 1.0


def comparar(datos: list[dict], x: str, y: str) -> tuple[float, float, float]:
    a, b = [d[x] for d in datos], [d[y] for d in datos]
    exacto = sum(i == j for i, j in zip(a, b)) / len(a)
    uno = sum(abs(i - j) <= 1 for i, j in zip(a, b)) / len(a)
    return exacto, uno, kappa_cuadratica(a, b)


if __name__ == "__main__":
    incompletos = [
        d["id"]
        for d in DATOS
        if not all(isinstance(d.get(k), int) and 1 <= d[k] <= 5 for k in ("juez", "integrante_1", "integrante_2"))
    ]
    if incompletos:
        print(f"Faltan calificaciones enteras (1-5) en calificaciones.json para: {', '.join(incompletos)}")
        sys.exit(1)

    print(f"{'Par comparado':<30}{'Exacto':>8}{'±1':>8}{'Kappa ponderada':>17}")
    for x, y in [("integrante_1", "integrante_2"), ("juez", "integrante_1"), ("juez", "integrante_2")]:
        e, u, k = comparar(DATOS, x, y)
        print(f"{x + ' vs ' + y:<30}{e:>8.0%}{u:>8.0%}{k:>17.2f}")

    desacuerdos = [
        d["id"]
        for d in DATOS
        if abs(d["juez"] - d["integrante_1"]) >= 2 or abs(d["juez"] - d["integrante_2"]) >= 2
    ]
    print("\nDesacuerdos relevantes (diferencia >= 2 puntos):", ", ".join(desacuerdos) if desacuerdos else "Ninguno")
