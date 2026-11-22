# src/reservas/servicios.py
from uuid import UUID
from .entidades import Cita, DobleReservaPaciente, Paciente
from .puertos import PuertoNotificacion, RepositorioAgenda


class ServicioNotificaciones:
    def __init__(self, puerto: PuertoNotificacion) -> None:
        self._puerto: PuertoNotificacion = puerto

    def encolar_recordatorio(self, cita: Cita) -> None:
        raise NotImplementedError("Registrar el mensaje en la cola (Redis)")

    def enviar_recordatorio(self, cita: Cita) -> None:
        self._puerto.enviar_recordatorio(cita)

    def enviar_por_correo(self, cita: Cita) -> None:
        raise NotImplementedError


class ServicioReservas:
    def __init__(
        self, repositorio: RepositorioAgenda, notificaciones: ServicioNotificaciones
    ) -> None:
        self._repositorio: RepositorioAgenda = repositorio
        self._notificaciones: ServicioNotificaciones = notificaciones

    def reservar_cita(self, paciente: Paciente, horario_id: UUID) -> Cita:
        horario = self._repositorio.bloquear_horario(horario_id)
        if not horario.esta_disponible():
            raise ValueError("Cupo no disponible")
        paciente_id = getattr(paciente, "_id", getattr(paciente, "id", None))
        fecha_hora = getattr(horario, "_fecha_hora", getattr(horario, "fecha_hora", None))
        if (
            paciente_id is not None
            and fecha_hora is not None
            and hasattr(self._repositorio, "tiene_cita_en_fecha")
            and self._repositorio.tiene_cita_en_fecha(paciente_id, fecha_hora)
        ):
            raise DobleReservaPaciente("El paciente ya tiene una cita activa en ese horario")
        horario.ocupar()
        cita = Cita.crear(paciente, horario)
        self._repositorio.guardar(cita)
        self._notificaciones.encolar_recordatorio(cita)
        return cita
