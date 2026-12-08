from datetime import datetime, timezone
from types import SimpleNamespace
from uuid import uuid4
from unittest.mock import AsyncMock
import pytest
from src.inscripcion.application.service import LegajoService
from src.inscripcion.application.notificaciones import NotificadorLegajo
from src.inscripcion.domain.exceptions import *

class FakeLegajoRepo:
    def __init__(self):
        self.cohorte = SimpleNamespace(id=uuid4(), anio=2026, nombre="Cohorte 1", inscripcion_abierta=True)
        self.legajo = SimpleNamespace(id=uuid4(), cohorte_id=self.cohorte.id, estado="EN_REVISION", usuario_id=None, email="alumno@ejemplo.com", numero_legajo=None)
        self.dni_duplicado = False
        # self.dnis_por_cohorte: set[tuple[UUID, str]] = set()
        self.auditorias = []
        self.creados = []
        self.guardar = AsyncMock(side_effect=lambda item: item)
        self.preparar_cuenta_estudiante = AsyncMock(return_value=None)
    async def obtener_cohorte(self, _): return self.cohorte
    # async def existe_dni_en_cohorte(self, cohorte_id, dni): return self.dni_duplicado or ((cohorte_id, dni) in self.dnis_por_cohorte)
    async def existe_inscripcion_en_cohorte_y_carrera(self, cohorte_id, dni, carrera_elegida):
        if self.dni_duplicado:
            return True
        return any(
            item.cohorte_id == cohorte_id
            and item.dni == dni
            and item.carrera_elegida.strip().lower() == carrera_elegida.strip().lower()
            for item in self.creados
        )
    async def contar_inscripciones_en_cohorte(self, cohorte_id, dni):
        return sum(
            1
            for item in self.creados
            if item.cohorte_id == cohorte_id and item.dni == dni
        )
    async def crear(self, datos):
        values = dict(datos)
        values.update(id=uuid4(), usuario_id=None, numero_legajo=None, semaforo="VERDE", semaforo_manual=False, fecha_activacion=None, created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc))
        item = SimpleNamespace(**values)
        self.creados.append(item)
        # self.dnis_por_cohorte.add((values["cohorte_id"], values["dni"]))
        return item
    async def listar(self, *, offset, limit, filtros): return ([], 0)
    async def obtener_por_id(self, _): return self.legajo
    async def contar_numeros_legajo(self, _): return 4
    async def agregar_auditoria(self, **kwargs): self.auditorias.append(kwargs)

@pytest.fixture
def repo(): return FakeLegajoRepo()


async def test_enviar_solicitud_notifica_al_aspirante_despues_de_guardar(repo, datos_legajo):
    repo.legajo = await repo.crear({**datos_legajo, "estado": "BORRADOR"})

    guardado_al_enviar = []

    async def enviar(*_):
        guardado_al_enviar.append(repo.guardar.await_count)

    transporte = AsyncMock(side_effect=enviar)
    service = LegajoService(repo, NotificadorLegajo(transporte))
    legajo, _ = await service.cambiar_estado(
        repo.legajo.id, nuevo_estado="PENDIENTE", comentario=None,
        usuario_email="coordinador@example.com", usuario_rol="COORDINADOR",
    )

    assert legajo.estado == "PENDIENTE"
    transporte.assert_awaited_once()
    assert transporte.call_args.args[0] == repo.legajo.email
    assert transporte.call_args.args[2] == "pendiente.html"
    assert guardado_al_enviar == [1]

@pytest.fixture
def datos_legajo(repo):
    return {"cohorte_id": repo.cohorte.id, "dni":"30456789", "apellido":"Pérez", "nombre":"Ana", "email":"ANA@EJEMPLO.COM", "email_alternativo":None, "telefono_movil":"2215551234", "domicilio_direccion":"Calle 1 123", "domicilio_ciudad":"La Plata", "domicilio_provincia":"Buenos Aires", "domicilio_pais":"Argentina", "titulo_grado":"Ingeniería", "titulo_posgrado":None, "tipo_carrera":"Especializacion", "carrera_elegida":"Sistemas", "motivacion":"Esta es una motivación suficientemente extensa para cumplir el mínimo requerido.", "solicita_beca":False, "tipo_beca":None}

@pytest.mark.asyncio
async def test_crear_legajo_exitoso_normaliza_datos(repo, datos_legajo):
    result = await LegajoService(repo).crear_legajo(datos_legajo, cohorte_autorizada=repo.cohorte.id)
    assert result.estado == "BORRADOR"
    assert result.dni == "30456789"
    assert result.email == "ana@ejemplo.com"

@pytest.mark.asyncio
async def test_crear_legajo_rechaza_cohorte_no_existente(repo, datos_legajo):
    repo.obtener_cohorte = AsyncMock(return_value=None)
    with pytest.raises(CohorteNoEncontrada): await LegajoService(repo).crear_legajo(datos_legajo, cohorte_autorizada=repo.cohorte.id)

@pytest.mark.asyncio
async def test_crear_legajo_requiere_enlace_de_cohorte(repo, datos_legajo):
    with pytest.raises(AccesoDenegado): await LegajoService(repo).crear_legajo(datos_legajo, cohorte_autorizada=None)

@pytest.mark.asyncio
async def test_crear_legajo_rechaza_inscripcion_cerrada(repo, datos_legajo):
    repo.cohorte.inscripcion_abierta = False
    with pytest.raises(InscripcionCerrada): await LegajoService(repo).crear_legajo(datos_legajo, cohorte_autorizada=repo.cohorte.id)

#@pytest.mark.asyncio
#async def test_crear_legajo_rechaza_dni_duplicado(repo, datos_legajo):
#    repo.dni_duplicado = True
#    with pytest.raises(ConflictoLegajo): await LegajoService(repo).crear_legajo(datos_legajo, cohorte_autorizada=repo.cohorte.id)

@pytest.mark.asyncio
async def test_crear_legajo_rechaza_misma_carrera_en_misma_cohorte(repo, datos_legajo):
    service = LegajoService(repo)
    await service.crear_legajo(datos_legajo, cohorte_autorizada=repo.cohorte.id)

    with pytest.raises(ConflictoLegajo):
        await service.crear_legajo(datos_legajo, cohorte_autorizada=repo.cohorte.id)

@pytest.mark.asyncio
async def test_crear_legajo_permite_hasta_dos_carreras_en_misma_cohorte(repo, datos_legajo):
    service = LegajoService(repo)
    primera = await service.crear_legajo(datos_legajo, cohorte_autorizada=repo.cohorte.id)

    datos_segunda = dict(
        datos_legajo,
        tipo_carrera="Maestria",
        carrera_elegida="Maestria en Ciencia de Datos",
    )
    segunda = await service.crear_legajo(datos_segunda, cohorte_autorizada=repo.cohorte.id)

    assert primera.carrera_elegida == "Sistemas"
    assert segunda.carrera_elegida == "Maestria en Ciencia de Datos"
    assert len(repo.creados) == 2


@pytest.mark.asyncio
async def test_crear_legajo_rechaza_tercera_carrera_en_misma_cohorte(repo, datos_legajo):
    service = LegajoService(repo)
    await service.crear_legajo(datos_legajo, cohorte_autorizada=repo.cohorte.id)
    await service.crear_legajo(
        dict(datos_legajo, tipo_carrera="Maestria", carrera_elegida="Maestria en Ciencia de Datos"),
        cohorte_autorizada=repo.cohorte.id,
    )

    datos_tercera = dict(
        datos_legajo,
        tipo_carrera="Doctorado",
        carrera_elegida="Especialización en Inteligencia Artificial",
    )
    with pytest.raises(ConflictoLegajo) as exc_info:
        await service.crear_legajo(datos_tercera, cohorte_autorizada=repo.cohorte.id)

    assert "2 carreras" in str(exc_info.value)

@pytest.mark.asyncio
async def test_listar_calcula_paginacion(repo):
    result = await LegajoService(repo).listar_legajos(page=2, limit=10, filtros={})
    assert result == {"data": [], "page": 2, "limit": 10, "total": 0, "pages": 0}

@pytest.mark.asyncio
async def test_obtener_legajo_rechaza_no_encontrado(repo):
    repo.obtener_por_id = AsyncMock(return_value=None)
    with pytest.raises(LegajoNoEncontrado): await LegajoService(repo).obtener_legajo(uuid4(), usuario_email="x", usuario_rol="COORDINADOR")

@pytest.mark.asyncio
async def test_obtener_legajo_restringe_a_no_titular(repo):
    with pytest.raises(AccesoDenegado): await LegajoService(repo).obtener_legajo(repo.legajo.id, usuario_email="x", usuario_rol="ESTUDIANTE")

@pytest.mark.asyncio
async def test_obtener_legajo_permite_coordinador(repo):
    assert await LegajoService(repo).obtener_legajo(repo.legajo.id, usuario_email="c", usuario_rol="COORDINADOR") is repo.legajo

@pytest.mark.asyncio
async def test_cambiar_estado_registra_auditoria(repo):
    legajo, token = await LegajoService(repo).cambiar_estado(repo.legajo.id, nuevo_estado="OBSERVADO", comentario="Falta documentación", usuario_email="coord@utn.edu.ar", usuario_rol="COORDINADOR")
    assert legajo.estado == "OBSERVADO"
    assert repo.auditorias[0]["estado_anterior"] == "EN_REVISION"
    assert token is None

@pytest.mark.asyncio
async def test_observar_exige_comentario(repo):
    with pytest.raises(ReglaNegocioInvalida): await LegajoService(repo).cambiar_estado(repo.legajo.id, nuevo_estado="OBSERVADO", comentario=" ", usuario_email="c", usuario_rol="COORDINADOR")

@pytest.mark.asyncio
@pytest.mark.parametrize("rol", ["CPR", "DOCENTE", "ESTUDIANTE", "ADMIN"])
async def test_cambiar_estado_rechaza_rol_no_coordinador(repo, rol):
    with pytest.raises(AccesoDenegado):
        await LegajoService(repo).cambiar_estado(repo.legajo.id, nuevo_estado="OBSERVADO", comentario="Motivo", usuario_email="d", usuario_rol=rol)
    assert repo.legajo.estado == "EN_REVISION"
    assert repo.auditorias == []
    repo.guardar.assert_not_awaited()

@pytest.mark.asyncio
async def test_cambiar_estado_rechaza_transicion_invalida(repo):
    with pytest.raises(TransicionNoPermitida): await LegajoService(repo).cambiar_estado(repo.legajo.id, nuevo_estado="ACTIVO", comentario=None, usuario_email="c", usuario_rol="COORDINADOR")

@pytest.mark.asyncio
async def test_completar_genera_numero_de_legajo(repo):
    legajo, _ = await LegajoService(repo).cambiar_estado(repo.legajo.id, nuevo_estado="COMPLETADO", comentario=None, usuario_email="c", usuario_rol="COORDINADOR")
    assert legajo.numero_legajo == "26-001-005"

@pytest.mark.asyncio
async def test_activar_prepara_cuenta_estudiante(repo):
    repo.legajo.estado = "COMPLETADO"
    repo.preparar_cuenta_estudiante.return_value = "token-activacion"
    legajo, token = await LegajoService(repo).cambiar_estado(repo.legajo.id, nuevo_estado="ACTIVO", comentario=None, usuario_email="c", usuario_rol="COORDINADOR")
    assert legajo.estado == "ACTIVO"
    assert token == "token-activacion"
    repo.preparar_cuenta_estudiante.assert_awaited_once_with(legajo)

@pytest.mark.asyncio
async def test_crear_legajo_permite_mismo_dni_en_otra_cohorte(repo, datos_legajo):
    otra_cohorte = SimpleNamespace(
        id=uuid4(), anio=2027, nombre="Cohorte 2", inscripcion_abierta=True
    )
    service = LegajoService(repo)

    primer_legajo = await service.crear_legajo(
        datos_legajo, cohorte_autorizada=repo.cohorte.id
    )

    repo.obtener_cohorte = AsyncMock(return_value=otra_cohorte)
    datos_segunda = dict(datos_legajo, cohorte_id=otra_cohorte.id, email="otro@ejemplo.com")

    segundo_legajo = await service.crear_legajo(
        datos_segunda, cohorte_autorizada=otra_cohorte.id
    )

    assert primer_legajo.cohorte_id == repo.cohorte.id
    assert segundo_legajo.cohorte_id == otra_cohorte.id
    assert segundo_legajo.dni == primer_legajo.dni
