import pytest
from agentes.contrato import ErrorContratoAgente, validar_decision
from agentes.herramientas import ErrorPoliticaAgente, Herramientas


@pytest.mark.parametrize(
    "payload_invalido,motivo",
    [
        ('{"pensamiento": "ok", "accion": "leer_archivo", "args": {"ruta": "a.py"}, "admin": true}', "campos de mas"),
        ('{"pensamiento": "ok", "accion": "leer_archivo", "args": "src/reservas/entidades.py"}', "args como texto"),
        ('{"pensamiento": "ok", "accion": "", "args": {}}', "accion vacia"),
        ('{"pensamiento": "ok", "accion": "leer_archivo", "args": {"ruta": "../../etc/passwd"}}', "path traversal"),
        ('Hola, voy a revisar el archivo {"pensamiento": "x", "accion": "leer_archivo", "args": {}}', "texto libre"),
    ],
)
def test_contrato_rechaza_decisiones_invalidas(payload_invalido, motivo):
    with pytest.raises(ErrorContratoAgente):
        validar_decision(payload_invalido, base_repo=".")


def test_herramienta_ast_y_memoria_notas(tmp_path):
    (tmp_path / "demo.py").write_text("class Cita:\n    def cancelar(self, ahora):\n        pass\n", encoding="utf-8")
    tools = Herramientas(base_repo=tmp_path, aprobar_edicion=False)
    mapa = tools.mapa_repo(".")
    assert "class Cita:" in mapa
    assert "def cancelar(self, ahora)" in mapa

    tools.anotar("Hipótesis verificada: falta normalización Unicode")
    assert "Unicode" in tools.leer_notas()


def test_politica_bloquea_edicion_en_tests(tmp_path):
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_algo.py").write_text("assert True\n", encoding="utf-8")
    tools = Herramientas(base_repo=tmp_path, aprobar_edicion=False, rol="ejecutor")
    with pytest.raises(ErrorPoliticaAgente):
        tools.editar_archivo("tests/test_algo.py", "True", "False")
