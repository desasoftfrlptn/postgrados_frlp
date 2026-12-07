from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timezone
from threading import Barrier
from uuid import UUID

import pytest
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from src.autenticacion.infraestructura.modelos import User
from src.inscripcion.application.workflow_estados import transicionar_legajo
from src.inscripcion.infrastructure.models import Cohorte, Legajo
from src.seguimiento_graduacion.aplicacion.alertas import enviar_alertas_pendientes
from src.seguimiento_graduacion.infraestructura.modelos import (
    AlertaRiesgo,
    SemaforoGraduacion,
)
from src.shared.limite_solicitudes.modelos import ContadorLimiteSolicitudes
from src.shared.limite_solicitudes.servicio import consumir_limite_solicitudes
from tests.conftest import EntornoPostgres

pytestmark = pytest.mark.postgres


def _crear_legajo(cohorte_id: UUID, *, dni: str, estado: str) -> Legajo:
    return Legajo(
        cohorte_id=cohorte_id,
        estado=estado,
        carreras=["Especialización"],
        dni=dni,
        apellido="Prueba",
        nombre=f"Aspirante {dni}",
        nacionalidad="Argentina",
        email=f"{dni}@example.com",
        email_alternativo=f"alternativo-{dni}@example.com",
        telefono_movil="2215551234",
        domicilio="Calle de prueba 1",
        ciudad="La Plata",
        provincia="Buenos Aires",
        pais="Argentina",
        titulo_grado="Ingeniería",
        como_conocio="web",
        motivacion="Motivación válida para una prueba de PostgreSQL.",
    )


def test_limitador_actualiza_unico_contador_de_forma_atomica(
    postgres: EntornoPostgres,
    sesion_postgres: Session,
) -> None:
    cantidad_hilos = 6
    barrera = Barrier(cantidad_hilos)

    def consumir() -> int:
        with Session(postgres.motor) as sesion:
            barrera.wait()
            return 1 if consumir_limite_solicitudes(
                sesion,
                clave="postgres:prueba-concurrente",
                limite=cantidad_hilos,
                segundos_ventana=3600,
            ).permitido else 0

    with ThreadPoolExecutor(max_workers=cantidad_hilos) as ejecutor:
        resultados = list(ejecutor.map(lambda _: consumir(), range(cantidad_hilos)))

    assert sum(resultados) == cantidad_hilos
    assert sesion_postgres.scalar(
        select(func.count(ContadorLimiteSolicitudes.id))
    ) == 1
    assert sesion_postgres.scalar(
        select(ContadorLimiteSolicitudes.cantidad)
    ) == cantidad_hilos


def test_alertas_omite_con_skip_locked_un_registro_bloqueado(
    postgres: EntornoPostgres,
    sesion_postgres: Session,
) -> None:
    cohorte = Cohorte(anio=2026, nombre="Prueba bloqueos de alertas")
    sesion_postgres.add(cohorte)
    sesion_postgres.flush()
    legajo = _crear_legajo(cohorte.id, dni="30000001", estado="Activo")
    sesion_postgres.add(legajo)
    sesion_postgres.flush()
    semaforo = SemaforoGraduacion(
        legajo_id=legajo.id,
        carrera="Especialización",
        estado="ROJO",
        motivo="Prueba",
        seminarios_adeudados=1,
        fecha_ultimo_avance=date(2025, 1, 1),
        fecha_cambio=datetime.now(timezone.utc),
        recalculado_en=datetime.now(timezone.utc),
    )
    sesion_postgres.add(semaforo)
    sesion_postgres.flush()
    alerta = AlertaRiesgo(
        semaforo_id=semaforo.id,
        motivo="Prueba de bloqueo",
        dias_restantes=-1,
    )
    sesion_postgres.add(alerta)
    sesion_postgres.commit()

    sesion_postgres.scalar(
        select(AlertaRiesgo)
        .where(AlertaRiesgo.id == alerta.id)
        .with_for_update()
    )
    with Session(postgres.motor) as otra_sesion:
        assert enviar_alertas_pendientes(otra_sesion) == 0

    sesion_postgres.rollback()
    assert sesion_postgres.get(AlertaRiesgo, alerta.id).destinatarios_definidos is False


def test_workflow_serializa_numeracion_al_bloquear_la_cohorte(
    postgres: EntornoPostgres,
    sesion_postgres: Session,
) -> None:
    coordinador = User(
        email="coordinador-postgres@example.com",
        password_hash="sin-uso",
        role="COORDINADOR",
    )
    cohorte = Cohorte(anio=2026, nombre="Prueba bloqueo de workflow")
    sesion_postgres.add_all((coordinador, cohorte))
    sesion_postgres.flush()
    legajos = [
        _crear_legajo(cohorte.id, dni=str(30000100 + indice), estado="En Revisión")
        for indice in range(2)
    ]
    sesion_postgres.add_all(legajos)
    sesion_postgres.commit()
    ids_legajos = [legajo.id for legajo in legajos]
    id_usuario = coordinador.id
    barrera = Barrier(2)

    def aprobar(id_legajo: UUID) -> str | None:
        with Session(postgres.motor) as sesion:
            usuario = sesion.get(User, id_usuario)
            assert usuario is not None
            barrera.wait()
            return transicionar_legajo(
                sesion,
                legajo_id=id_legajo,
                usuario=usuario,
                accion="APROBAR",
            ).legajo.numero_legajo

    with ThreadPoolExecutor(max_workers=2) as ejecutor:
        numeros = set(ejecutor.map(aprobar, ids_legajos))

    assert numeros == {"26-001-001", "26-001-002"}
