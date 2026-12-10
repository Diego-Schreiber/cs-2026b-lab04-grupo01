# src/reservas/entidades.py
from __future__ import annotations

from datetime import datetime
from uuid import UUID, uuid4

from .estado_cita import EstadoCita


class DobleReservaPaciente(Exception):
    """El paciente ya posee una cita activa en la misma fecha y hora."""


class CancelacionTardia(Exception):
    """No se permite cancelar o reprogramar una cita con menos de 2 horas de anticipación."""


class CupoNoDisponible(Exception):
    """El horario destino ya se encuentra ocupado."""


class AccesoMultiClinicaDenegado(Exception):
    """Intento de operar sobre un horario o cita de otra clínica (ADR-008)."""


class ReprogramacionInvalida(Exception):
    """La cita no está activa o el horario destino coincide con el origen."""


class Especialidad:
    def __init__(self, id: int, nombre: str) -> None:
        self._id = id
        self._nombre = nombre


class Paciente:
    def __init__(self, dni: str, nombres: str, celular: str, correo: str) -> None:
        self._id: UUID = uuid4()
        self._dni = dni
        self._nombres = nombres
        self._celular = celular
        self._correo = correo


class Horario:
    def __init__(
        self,
        fecha_hora: datetime,
        duracion_min: int,
        tenant_id: str = "CL-AQP-01",
        especialidad: str = "General",
    ) -> None:
        self._id: UUID = uuid4()
        self._fecha_hora = fecha_hora
        self._duracion_min = duracion_min
        self._tenant_id = tenant_id
        self._especialidad = especialidad
        self._ocupado = False

    def esta_disponible(self) -> bool:
        return not self._ocupado

    def ocupar(self) -> None:
        if self._ocupado:
            raise ValueError("Horario ocupado")
        self._ocupado = True

    def liberar(self) -> None:
        self._ocupado = False


class Medico:
    def __init__(self, nombre_completo: str, cmp: str, especialidad: Especialidad) -> None:
        self._id: UUID = uuid4()
        self._nombre_completo = nombre_completo
        self._cmp = cmp
        self._especialidad: Especialidad = especialidad
        self._horarios: list[Horario] = []

    def ofrecer(self, horario: Horario) -> None:
        self._horarios.append(horario)


class Cita:
    def __init__(self, paciente: Paciente, horario: Horario) -> None:
        self._id: UUID = uuid4()
        self._paciente: Paciente = paciente
        self._horario: Horario = horario
        self._estado: EstadoCita = EstadoCita.RESERVADA
        self._fecha_registro = datetime.now()

    @property
    def id(self) -> UUID:
        return self._id

    @property
    def estado(self) -> EstadoCita:
        return self._estado

    @staticmethod
    def crear(paciente: Paciente, horario: Horario) -> "Cita":
        return Cita(paciente, horario)

    def confirmar(self) -> None:
        self._estado = EstadoCita.CONFIRMADA

    def verificar_anticipacion(self, ahora: datetime | None) -> None:
        if ahora is not None and (self._horario._fecha_hora - ahora).total_seconds() < 7200:
            raise CancelacionTardia("Se requieren al menos 2 horas de anticipación.")

    def cancelar(self, ahora: datetime | None = None) -> None:
        self.verificar_anticipacion(ahora)
        self._estado = EstadoCita.CANCELADA
        self._horario.liberar()

    def reprogramar(self, nuevo_horario: Horario, ahora: datetime | None = None) -> None:
        if self._estado not in (EstadoCita.RESERVADA, EstadoCita.CONFIRMADA):
            raise ReprogramacionInvalida("Solo se reprograman citas activas.")
        if nuevo_horario._id == self._horario._id:
            raise ReprogramacionInvalida("El horario destino debe ser distinto al actual.")
        if nuevo_horario._tenant_id != self._horario._tenant_id:
            raise AccesoMultiClinicaDenegado("No se permite reprogramar hacia otra clínica.")
        if nuevo_horario._especialidad != self._horario._especialidad:
            raise ReprogramacionInvalida("La especialidad del horario destino no coincide.")
        if not nuevo_horario.esta_disponible():
            raise CupoNoDisponible("El horario destino no está disponible.")
        self.verificar_anticipacion(ahora)
        anterior = self._horario
        nuevo_horario.ocupar()
        anterior.liberar()
        self._horario = nuevo_horario

    def marcar_atendida(self) -> None:
        self._estado = EstadoCita.ATENDIDA

    def marcar_no_asistio(self) -> None:
        self._estado = EstadoCita.NO_ASISTIO
