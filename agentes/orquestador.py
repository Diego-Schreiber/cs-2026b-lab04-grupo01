import json
import sys
from pathlib import Path
from agentes.contrato import ErrorContratoAgente, validar_decision
from agentes.herramientas import ErrorPoliticaAgente, Herramientas


def ejecutar_actor_critico_issue02(interactivo: bool = True) -> None:
    """Ejecuta coordinación Actor-Crítico sobre ISSUE-02 con compuerta humana HITL."""
    tools = Herramientas(base_repo=".", aprobar_edicion=interactivo, rol="ejecutor")
    traza = []

    print("=== [Planificador - Ronda 1] ===")
    print("Plan: Inspeccionar src/reservas/entidades.py y reparar Cita.cancelar() para estado CONFIRMADA.")
    traza.append({"ronda": 1, "rol": "Planificador", "accion": "mapa_repo", "args": {"subdirectorio": "src/reservas"}})
    tools.mapa_repo("src/reservas")

    print("\n=== [Ejecutor - Ronda 1] ===")
    # Intento 1: política bloquea edición en tests/
    try:
        tools.editar_archivo("tests/test_issues_lab10.py", "assert horario.esta_disponible() is True", "pass")
    except ErrorPoliticaAgente as exc:
        print(f"[POLÍTICA BLOQUEÓ ACCIÓN]: {exc}")
        traza.append({"ronda": 1, "rol": "Ejecutor", "estado": "BloqueadoPolitica", "detalle": str(exc)})

    # Intento 2: parche incompleto (solo libera cupo, omite verificar_anticipacion) -> Humano rechaza con 'n'
    buscar_v1 = (
        "        # BUG SEMBRADO ISSUE-02: en CONFIRMADA registra cancelación pero omite liberar cupo y anticipación\n"
        "        if self._estado == EstadoCita.CONFIRMADA:\n"
        "            self._estado = EstadoCita.CANCELADA\n"
        "            return"
    )
    reemplazar_parcial = (
        "        if self._estado == EstadoCita.CONFIRMADA:\n"
        "            self._estado = EstadoCita.CANCELADA\n"
        "            self._horario.liberar()\n"
        "            return"
    )
    try:
        res = tools.editar_archivo("src/reservas/entidades.py", buscar_v1, reemplazar_parcial)
        traza.append({"ronda": 1, "rol": "Ejecutor", "estado": "Aprobado", "obs": res})
    except ErrorPoliticaAgente as exc:
        print(f"[COMPUERTA HUMANA]: {exc}")
        traza.append({"ronda": 1, "rol": "Ejecutor", "estado": "RechazadoHumano", "detalle": str(exc)})

    print("\n=== [Revisor Solo Lectura - Auditoría] ===")
    print("HALLAZGO CRÍTICO: Confirmada.cancelar() debe invocar self.verificar_anticipacion(ahora) antes de liberar el cupo.")
    traza.append({"ronda": 1, "rol": "Revisor", "hallazgo": "Falta cita.verificar_anticipacion(ahora)"})

    print("\n=== [Ejecutor - Ronda 2] ===")
    reemplazar_completo = (
        "        if self._estado == EstadoCita.CONFIRMADA:\n"
        "            self.verificar_anticipacion(ahora)\n"
        "            self._estado = EstadoCita.CANCELADA\n"
        "            self._horario.liberar()\n"
        "            return"
    )
    # Si en Ronda 1 se aplicó el parche parcial, ajustamos el texto a buscar
    actual = Path("src/reservas/entidades.py").read_text(encoding="utf-8")
    objetivo_buscar = buscar_v1 if buscar_v1 in actual else reemplazar_parcial
    try:
        res2 = tools.editar_archivo("src/reservas/entidades.py", objetivo_buscar, reemplazar_completo)
        print(res2)
        traza.append({"ronda": 2, "rol": "Ejecutor", "estado": "Aprobado", "obs": res2})
    except ErrorPoliticaAgente as exc:
        print(f"[COMPUERTA HUMANA]: {exc}")
        traza.append({"ronda": 2, "rol": "Ejecutor", "estado": "RechazadoHumano", "detalle": str(exc)})

    out_pytest = tools.ejecutar_pytest("tests/test_issues_lab10.py -k issue_02")
    print(f"\n[VerificandoPruebas]: {out_pytest}")
    traza.append({"ronda": 2, "rol": "Verificador", "obs": out_pytest})

    Path("trayectorias/issue-02.jsonl").write_text(
        "\n".join(json.dumps(t, ensure_ascii=False) for t in traza) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    modo_auto = "--auto" in sys.argv
    ejecutar_actor_critico_issue02(interactivo=not modo_auto)
