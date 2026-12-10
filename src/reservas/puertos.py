# src/reservas/puertos.py
from abc import ABC, abstractmethod
from datetime import date, datetime
from uuid import UUID

from .entidades import Cita, Horario


class RepositorioAgenda(ABC):
    @abstractmethod
    def bloquear_horario(self, horario_id: UUID) -> Horario: ...

    @abstractmethod
    def buscar_horarios_alternativos(self, medico_id: UUID, fecha: date) -> list[Horario]: ...

    @abstractmethod
    def guardar(self, cita: Cita) -> None: ...

    def obtener_cita(self, cita_id: UUID) -> Cita:
        raise NotImplementedError("El repositorio debe implementar obtener_cita")

    def tiene_cita_en_fecha(self, paciente_id: UUID, fecha_hora: datetime) -> bool:
        return False


class PuertoNotificacion(ABC):
    @abstractmethod
    def enviar_recordatorio(self, cita: Cita) -> bool: ...
