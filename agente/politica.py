import re
from dataclasses import dataclass, field
from typing import Callable, Optional

@dataclass
class Decision:
    permitido: bool
    motivo: str = ""

@dataclass
class Politica:
    herramientas_permitidas: set = field(default_factory=lambda: {"listar_archivos", "leer_archivo", "buscar", "ejecutar_pruebas", "editar_archivo", "ejecutar_comando", "leer_recurso", "cupos_disponibles", "citas_del_dia", "reservar_cita_borrador"})
    comandos_permitidos: tuple = (r"^python -m pytest\b", r"^radon cc\b", r"^lint-imports\b", r"^git (status|diff)\b")
    rutas_protegidas: tuple = ("tests/",)
    max_pasos: int = 15
    aprobar_edicion: Optional[Callable] = None
    requieren_aprobacion: set = field(default_factory=set)
    aprobar: Optional[Callable] = None

    def evaluar(self, accion: str, args: dict, paso: int) -> Decision:
        if paso > self.max_pasos:
            return Decision(False, f"Se alcanzó el máximo de {self.max_pasos} pasos")
        if accion not in self.herramientas_permitidas:
            return Decision(False, f"Herramienta no permitida: {accion}")
        if accion in self.requieren_aprobacion and not (self.aprobar and self.aprobar(accion, args)):
            return Decision(False, f"{accion} requiere aprobación humana y no fue aprobada")
        return Decision(True)
