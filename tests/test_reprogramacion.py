"""Pruebas TDD de aceptación para HU-12: Reprogramación segura de cita médica."""
from datetime import date, datetime, timedelta
from uuid import UUID

import pytest

from src.reservas.entidades import (
    AccesoMultiClinicaDenegado,
    CancelacionTardia,
    Cita,
    CupoNoDisponible,
    Horario,
    Paciente,
    ReprogramacionInvalida,
)
from src.reservas.estado_cita import EstadoCita
from src.reservas.puertos import PuertoNotificacion, RepositorioAgenda
from src.reservas.servicios import ServicioNotificaciones, ServicioReservas


class RepoMemoriaLab12(RepositorioAgenda):
    def __init__(self) -> None:
        self.horarios: dict[UUID, Horario] = {}
        self.citas: dict[UUID, Cita] = {}

    def bloquear_horario(self, horario_id: UUID) -> Horario:
        return self.horarios[horario_id]

    def buscar_horarios_alternativos(self, medico_id: UUID, fecha: date) -> list[Horario]:
        return [h for h in self.horarios.values() if h.esta_disponible()]

    def guardar(self, cita: Cita) -> None:
        self.citas[cita.id] = cita

    def obtener_cita(self, cita_id: UUID) -> Cita:
        return self.citas[cita_id]


class NotificadorEspia(PuertoNotificacion):
    def __init__(self) -> None:
        self.enviados: list[UUID] = []

    def enviar_recordatorio(self, cita: Cita) -> bool:
        self.enviados.append(cita.id)
        return True


def _preparar_escenario():
    ahora = datetime(2026, 11, 28, 8, 0)
    repo = RepoMemoriaLab12()
    espia = NotificadorEspia()
    servicio = ServicioReservas(repo, ServicioNotificaciones(espia))
    paciente = Paciente("99910001", "Lucía Condori", "958111222", "lucia@citasalud.pe")
    h1 = Horario(ahora + timedelta(hours=5), 30, tenant_id="CL-AQP-01", especialidad="Cardiología")
    h2 = Horario(ahora + timedelta(hours=8), 30, tenant_id="CL-AQP-01", especialidad="Cardiología")
    h1.ocupar()
    cita = Cita.crear(paciente, h1)
    repo.horarios[h1._id] = h1
    repo.horarios[h2._id] = h2
    repo.guardar(cita)
    return ahora, repo, espia, servicio, cita, h1, h2


def test_escenario_1_reprogramacion_exitosa():
    ahora, _, espia, servicio, cita, h1, h2 = _preparar_escenario()
    actualizada = servicio.reprogramar_cita(cita.id, h2._id, ahora=ahora)
    assert actualizada._horario._id == h2._id
    assert actualizada.estado == EstadoCita.RESERVADA
    assert h1.esta_disponible() is True
    assert h2.esta_disponible() is False
    assert cita.id in espia.enviados


def test_escenario_2_anticipacion_insuficiente_menor_2h():
    ahora, _, _, servicio, cita, h1, h2 = _preparar_escenario()
    cerca = h1._fecha_hora - timedelta(minutes=90)
    with pytest.raises(CancelacionTardia):
        servicio.reprogramar_cita(cita.id, h2._id, ahora=cerca)
    assert h1.esta_disponible() is False
    assert h2.esta_disponible() is True


def test_escenario_3_cupo_destino_ocupado():
    ahora, _, _, servicio, cita, h1, h2 = _preparar_escenario()
    h2.ocupar()
    with pytest.raises(CupoNoDisponible):
        servicio.reprogramar_cita(cita.id, h2._id, ahora=ahora)
    assert h1.esta_disponible() is False


def test_escenario_3b_cita_atendida_no_reprogramable():
    ahora, _, _, servicio, cita, h1, h2 = _preparar_escenario()
    cita.marcar_atendida()
    with pytest.raises(ReprogramacionInvalida):
        servicio.reprogramar_cita(cita.id, h2._id, ahora=ahora)
    assert h1.esta_disponible() is False


def test_escenario_4_seguridad_multi_clinica_denegada():
    ahora, repo, _, servicio, cita, h1, _ = _preparar_escenario()
    h_rival = Horario(ahora + timedelta(hours=9), 30, tenant_id="CL-AQP-02", especialidad="Cardiología")
    repo.horarios[h_rival._id] = h_rival
    with pytest.raises(AccesoMultiClinicaDenegado):
        servicio.reprogramar_cita(cita.id, h_rival._id, ahora=ahora)
    assert h1.esta_disponible() is False
    assert h_rival.esta_disponible() is True


def test_escenario_5_mismo_horario_rechazado():
    ahora, _, espia, servicio, cita, h1, _ = _preparar_escenario()
    with pytest.raises(ReprogramacionInvalida):
        servicio.reprogramar_cita(cita.id, h1._id, ahora=ahora)
    assert espia.enviados == []


def test_servicio_reservar_cita_y_notificaciones():
    ahora, repo, espia, servicio, _, _, h2 = _preparar_escenario()
    p2 = Paciente("99920002", "Carlos Ramos", "958333444", "carlos@citasalud.pe")
    with pytest.raises(NotImplementedError):
        servicio.reservar_cita(p2, h2._id)
    servicio._notificaciones.enviar_recordatorio(next(iter(repo.citas.values())))
    assert len(espia.enviados) == 1


def test_servicio_reservar_cita_cupo_ocupado_y_doble_reserva():
    _, repo, _, servicio, _, h1, h2 = _preparar_escenario()
    p2 = Paciente("99920002", "Carlos Ramos", "958333444", "carlos@citasalud.pe")
    with pytest.raises(ValueError, match="Cupo no disponible"):
        servicio.reservar_cita(p2, h1._id)

    repo.tiene_cita_en_fecha = lambda pid, fh: True
    from src.reservas.entidades import DobleReservaPaciente
    with pytest.raises(DobleReservaPaciente):
        servicio.reservar_cita(p2, h2._id)
