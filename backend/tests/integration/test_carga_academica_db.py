"""Pruebas de integración de carga académica (US-B-002 y US-B-003) contra PostgreSQL real.

Siguen el mismo patrón que test_cohortes_documentos.py: cada test crea un esquema
aislado en fenix_postgrado_test, arma las tablas, le pega a la API con httpx y al
final borra el esquema. Sin TEST_DATABASE_URL, pytest los omite.
"""
import os
from datetime import datetime, timedelta, timezone
from uuid import uuid4

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy import func, select
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.schema import CreateSchema, DropSchema

from src.main import app
from src.shared.database.connection import Base, DB_SCHEMA
from src.shared.database.session import get_db
from src.shared.auth.jwt import crear_token_acceso
from src.shared.auth.orm_models import Usuario
from src.inscripcion.infrastructure.orm_models import Cohorte, Legajo
from src.carga_academica.infrastructure.orm_models import (
    Asistencia,
    InscripcionSeminario,
    Seminario,
)

pytestmark = [pytest.mark.asyncio, pytest.mark.integration]

HOY = datetime.now(timezone.utc).date()
# Fechas pasadas: una clase con fecha futura no se puede confirmar como dictada.
FECHA_1 = HOY - timedelta(days=3)
FECHA_2 = HOY - timedelta(days=2)


# ---------- Entorno: base real con un esquema aislado por test ----------

@pytest_asyncio.fixture
async def entorno(monkeypatch):
    valor = os.getenv("TEST_DATABASE_URL")
    if not valor:
        pytest.skip("Requiere TEST_DATABASE_URL apuntando a fenix_postgrado_test")
    url = make_url(valor)
    if url.database != "fenix_postgrado_test" or url.query:
        pytest.fail("La base debe ser fenix_postgrado_test, sin parametros")
    schema = "test_carga_" + uuid4().hex
    engine = create_async_engine(
        url.set(drivername="postgresql+asyncpg"),
        execution_options={"schema_translate_map": {DB_SCHEMA: schema}},
    )
    monkeypatch.setenv("JWT_SECRET", "secreto-exclusivo-de-pruebas-api-1234567890")
    try:
        async with engine.begin() as conn:
            await conn.execute(CreateSchema(schema))
            await conn.run_sync(Base.metadata.create_all)
        async with AsyncSession(engine, expire_on_commit=False) as db:
            async def override_db():
                yield db
            anterior = app.dependency_overrides.get(get_db)
            app.dependency_overrides[get_db] = override_db
            try:
                async with AsyncClient(
                    transport=ASGITransport(app=app), base_url="http://test/api/v1"
                ) as client:
                    yield client, db
            finally:
                if anterior is None:
                    app.dependency_overrides.pop(get_db, None)
                else:
                    app.dependency_overrides[get_db] = anterior
    finally:
        try:
            async with engine.begin() as conn:
                await conn.execute(DropSchema(schema, cascade=True, if_exists=True))
        finally:
            await engine.dispose()


# ---------- Datos de prueba ----------

async def usuario(db, rol, email=None):
    obj = Usuario(id=uuid4(), nombre="Usuario de prueba",
                  email=email or f"{uuid4().hex}@example.com",
                  password_hash="sin-login", rol=rol, activo=True)
    db.add(obj)
    await db.commit()
    return obj


def auth(user):
    return {"Authorization": "Bearer " + crear_token_acceso(user.id)}


async def cohorte(db):
    obj = Cohorte(id=uuid4(), anio=2026, nombre=f"Cohorte {uuid4().hex}",
                  inscripcion_abierta=True, fecha_inicio=None)
    db.add(obj)
    await db.commit()
    return obj


async def legajo(db, cohorte_id, apellido, nombre, dni):
    obj = Legajo(id=uuid4(), cohorte_id=cohorte_id, dni=dni, apellido=apellido, nombre=nombre,
        email=f"{uuid4().hex}@example.com", telefono_movil="123456",
        domicilio_direccion="Calle 1", domicilio_ciudad="La Plata",
        domicilio_provincia="Buenos Aires", domicilio_pais="Argentina",
        titulo_grado="Licenciatura", carrera_elegida="Maestria en Sistemas",
        motivacion="Legajo ficticio para probar carga academica contra una base aislada.",
        tipo_carrera="Maestria", solicita_beca=False, estado="ACTIVO",
        semaforo="VERDE", semaforo_manual=False)
    db.add(obj)
    await db.commit()
    return obj


async def seminario(db, email_docente):
    obj = Seminario(id=uuid4(), nombre="Seminario de prueba", codigo=uuid4().hex[:12],
                    horas_catedra=30, docente="Docente de prueba", email_docente=email_docente)
    db.add(obj)
    await db.commit()
    return obj


async def inscribir(db, seminario_id, legajo_id):
    db.add(InscripcionSeminario(id=uuid4(), seminario_id=seminario_id, legajo_id=legajo_id))
    await db.commit()


async def escenario(db):
    """Un seminario con su docente, un coordinador y dos alumnos inscriptos."""
    docente = await usuario(db, "docente")
    coordinador = await usuario(db, "coordinador")
    sem = await seminario(db, docente.email)
    c = await cohorte(db)
    ana = await legajo(db, c.id, "Alvarez", "Ana", "30111222")
    luis = await legajo(db, c.id, "Benitez", "Luis", "30333444")
    await inscribir(db, sem.id, ana.id)
    await inscribir(db, sem.id, luis.id)
    return sem, docente, coordinador, ana, luis


async def crear_clase(client, coordinador, sem, fecha):
    r = await client.post(f"seminarios/{sem.id}/clases", headers=auth(coordinador),
                          json={"fecha": fecha.isoformat()})
    assert r.status_code == 201, r.text
    return r.json()["id"]


async def confirmar(client, docente, sem, clase_id):
    r = await client.patch(f"seminarios/{sem.id}/clases/{clase_id}", headers=auth(docente),
                           json={"dictada": True})
    assert r.status_code == 200, r.text


async def marcar(client, docente, sem, clase_id, legajo_id, presente):
    return await client.patch(f"seminarios/{sem.id}/asistencias", headers=auth(docente), json={
        "claseId": clase_id, "legajoId": str(legajo_id), "presente": presente})


# ---------- Tests ----------

async def test_flujo_completo_asistencia_y_planilla(entorno):
    """Coordinador programa, docente confirma y carga, y la planilla calcula el % (BR-002)."""
    client, db = entorno
    sem, docente, coordinador, ana, luis = await escenario(db)

    clase_1 = await crear_clase(client, coordinador, sem, FECHA_1)
    clase_2 = await crear_clase(client, coordinador, sem, FECHA_2)
    await confirmar(client, docente, sem, clase_1)
    await confirmar(client, docente, sem, clase_2)

    # Ana viene a las dos clases; Luis solo a la primera
    assert (await marcar(client, docente, sem, clase_1, ana.id, True)).status_code == 200
    assert (await marcar(client, docente, sem, clase_2, ana.id, True)).status_code == 200
    assert (await marcar(client, docente, sem, clase_1, luis.id, True)).status_code == 200

    r = await client.get(f"seminarios/{sem.id}/estudiantes", headers=auth(docente))
    assert r.status_code == 200, r.text
    planilla = r.json()
    assert planilla["fechas"] == [FECHA_1.isoformat(), FECHA_2.isoformat()]
    alumnos = {a["apellido"]: a for a in planilla["alumnos"]}
    assert alumnos["Alvarez"]["asistencias"] == ["P", "P"]
    assert alumnos["Alvarez"]["porcentaje"] == 100.0
    assert alumnos["Benitez"]["asistencias"] == ["P", "A"]
    assert alumnos["Benitez"]["porcentaje"] == 50.0


async def test_tildar_y_destildar_deja_una_sola_fila(entorno):
    """El upsert (UNIQUE + ON CONFLICT) solo se puede probar contra Postgres real."""
    client, db = entorno
    sem, docente, coordinador, ana, _ = await escenario(db)
    clase = await crear_clase(client, coordinador, sem, FECHA_1)
    await confirmar(client, docente, sem, clase)

    for presente in (True, False, True):
        r = await marcar(client, docente, sem, clase, ana.id, presente)
        assert r.status_code == 200, r.text

    cantidad = await db.scalar(
        select(func.count()).select_from(Asistencia).where(Asistencia.legajo_id == ana.id)
    )
    assert cantidad == 1
    celdas = r.json()["asistencias"]
    assert {"legajoId": str(ana.id), "presente": True} in celdas


async def test_reglas_de_clases(entorno):
    """Fecha repetida → 409; asistencia en clase sin confirmar → 409; docente no programa → 403."""
    client, db = entorno
    sem, docente, coordinador, ana, _ = await escenario(db)
    clase = await crear_clase(client, coordinador, sem, FECHA_1)

    repetida = await client.post(f"seminarios/{sem.id}/clases", headers=auth(coordinador),
                                 json={"fecha": FECHA_1.isoformat()})
    assert repetida.status_code == 409

    sin_confirmar = await marcar(client, docente, sem, clase, ana.id, True)
    assert sin_confirmar.status_code == 409

    docente_programa = await client.post(f"seminarios/{sem.id}/clases", headers=auth(docente),
                                         json={"fecha": FECHA_2.isoformat()})
    assert docente_programa.status_code == 403


async def test_clase_de_otro_seminario_y_alumno_ajeno(entorno):
    """IDOR: una clase de otro seminario da 404; un legajo no inscripto da 422."""
    client, db = entorno
    sem, docente, coordinador, ana, _ = await escenario(db)
    otro = await seminario(db, docente.email)
    clase_ajena = await crear_clase(client, coordinador, otro, FECHA_1)
    await confirmar(client, docente, otro, clase_ajena)

    r = await marcar(client, docente, sem, clase_ajena, ana.id, True)
    assert r.status_code == 404

    clase = await crear_clase(client, coordinador, sem, FECHA_1)
    await confirmar(client, docente, sem, clase)
    r = await marcar(client, docente, sem, clase, uuid4(), True)
    assert r.status_code == 422


async def test_permisos_br007(entorno):
    """Sin token → 401; docente de otro seminario → 403; coordinador ve todo."""
    client, db = entorno
    sem, _, coordinador, _, _ = await escenario(db)
    ajeno = await usuario(db, "docente")

    assert (await client.get(f"seminarios/{sem.id}/clases")).status_code == 401
    assert (await client.get(f"seminarios/{sem.id}/clases", headers=auth(ajeno))).status_code == 403
    assert (await client.get(f"seminarios/{sem.id}/estudiantes", headers=auth(ajeno))).status_code == 403
    assert (await client.get(f"seminarios/{sem.id}/clases", headers=auth(coordinador))).status_code == 200
