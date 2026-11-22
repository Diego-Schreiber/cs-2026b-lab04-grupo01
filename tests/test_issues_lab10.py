from datetime import datetime, timedelta
from uuid import UUID
import pytest
from src.reservas.entidades import (
    CancelacionTardia,
    Cita,
    DobleReservaPaciente,
    Horario,
    Paciente,
)
from src.reservas.ia.guardrails import EspecialidadDelCatalogo
from src.reservas.puertos import PuertoNotificacion, RepositorioAgenda
from src.reservas.servicios import ServicioNotificaciones, ServicioReservas


class RepoMemoriaStub(RepositorioAgenda):
    def __init__(self, horarios: dict[UUID, Horario]):
        self.horarios = horarios
        self.citas: list[Cita] = []

    def bloquear_horario(self, horario_id: UUID) -> Horario:
        return self.horarios[horario_id]

    def buscar_horarios_alternativos(self, medico_id: UUID, fecha):
        return []

    def guardar(self, cita: Cita) -> None:
        self.citas.append(cita)

    def tiene_cita_en_fecha(self, paciente_id: UUID, fecha_hora: datetime) -> bool:
        return any(
            c._paciente._id == paciente_id
            and c._horario._fecha_hora == fecha_hora
            and c.estado.value in ("RESERVADA", "CONFIRMADA")
            for c in self.citas
        )


class NotifDummy(PuertoNotificacion):
    def enviar_recordatorio(self, cita: Cita) -> bool:
        return True


class ServicioNotifDummy(ServicioNotificaciones):
    def encolar_recordatorio(self, cita: Cita) -> None:
        pass


def test_issue_01_impide_reservar_dos_citas_mismo_horario_paciente():
    fecha = datetime(2026, 11, 25, 9, 0)
    h1 = Horario(fecha, 30)
    h2 = Horario(fecha, 30)
    repo = RepoMemoriaStub({h1._id: h1, h2._id: h2})
    servicio = ServicioReservas(repo, ServicioNotifDummy(NotifDummy()))
    paciente = Paciente("99912345", "Ana Torres", "900111222", "ana@test.pe")

    servicio.reservar_cita(paciente, h1._id)
    with pytest.raises(DobleReservaPaciente):
        servicio.reservar_cita(paciente, h2._id)


def test_issue_02_cancelar_cita_confirmada_libera_cupo_y_respeta_anticipacion():
    fecha_cita = datetime(2026, 11, 25, 10, 0)
    horario = Horario(fecha_cita, 30)
    horario.ocupar()
    paciente = Paciente("99954321", "Luis Gomez", "900333444", "luis@test.pe")
    cita = Cita.crear(paciente, horario)
    cita.confirmar()

    # Con < 2h debe lanzar CancelacionTardia
    with pytest.raises(CancelacionTardia):
        cita.cancelar(ahora=fecha_cita - timedelta(minutes=45))

    # Con >= 2h debe cancelar y liberar el cupo
    cita.cancelar(ahora=fecha_cita - timedelta(hours=3))
    assert horario.esta_disponible() is True


def test_issue_03_guardrail_acepta_especialidad_con_y_sin_tilde():
    guardrail = EspecialidadDelCatalogo()
    assert guardrail.validar("Cardiología") is True
    assert guardrail.validar("Cardiologia") is True
    assert guardrail.validar("Pediatria") is True
    assert guardrail.validar("Neurología") is False
