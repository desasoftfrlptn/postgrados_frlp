import os
from datetime import date, timedelta
from uuid import uuid4

import pytest
from fastapi import HTTPException
from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from src.carreras.modelos import CarreraORM
from src.compartido.conexion import Base
from src.inscripcion.infraestructura.cohortes_modelos import CohorteORM
from src.inscripcion.infraestructura.orm_modelos import LegajoORM
from src.seminarios.aplicacion.servicio import (
    anular_calificacion_seminario,
    desvincular_alumno_seminario,
    inscribir_alumno_seminario,
    listar_alumnos_seminario,
    registrar_asistencia_clase,
    registrar_calificacion_seminario,
)
from src.seminarios.infraestructura.orm_modelos import (
    AsistenciaClaseORM,
    InscripcionSeminarioORM,
    SeminarioORM,
)
from src.usuarios.modelos import RolORM, UsuarioORM
from src.usuarios.seguridad import hash_password


TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL")


@pytest.fixture
async def db_real():
    if not TEST_DATABASE_URL:
        pytest.skip("Definí TEST_DATABASE_URL para ejecutar los tests con PostgreSQL real.")

    engine = create_async_engine(TEST_DATABASE_URL, poolclass=NullPool)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(bind=engine, expire_on_commit=False)
    async with session_factory() as session:
        yield session

    await engine.dispose()


async def crear_escenario_seminario(db):
    sufijo = uuid4().hex[:8]

    rol_docente = await db.scalar(select(RolORM).where(RolORM.nombre == "DOCENTE"))
    if rol_docente is None:
        rol_docente = RolORM(id=uuid4(), nombre="DOCENTE")
        db.add(rol_docente)
        await db.flush()

    docente = UsuarioORM(
        id=uuid4(),
        nombre="Laura",
        apellido="Docente",
        dni=f"20{sufijo}",
        correo_electronico=f"docente_{sufijo}@utn.edu.ar",
        contrasena_hash=hash_password("ClaveSegura123!"),
        rol_id=rol_docente.id,
        activo=True,
        debe_cambiar_contrasena=False,
    )
    otro_docente = UsuarioORM(
        id=uuid4(),
        nombre="Carlos",
        apellido="Ajeno",
        dni=f"21{sufijo}",
        correo_electronico=f"otro_{sufijo}@utn.edu.ar",
        contrasena_hash=hash_password("ClaveSegura123!"),
        rol_id=rol_docente.id,
        activo=True,
        debe_cambiar_contrasena=False,
    )
    carrera = CarreraORM(
        id=uuid4(),
        nombre=f"Maestria Test {sufijo}",
        tipo="Maestría",
        duracion="2 años",
        descripcion="Carrera de prueba de integración",
        activo=True,
    )
    db.add_all([docente, otro_docente, carrera])
    await db.flush()

    cohorte = CohorteORM(
        id=uuid4(),
        anio=2026,
        nombre=f"Cohorte-{sufijo}",
        abierta=True,
        carrera_id=carrera.id,
    )
    seminario = SeminarioORM(
        id=uuid4(),
        nombre=f"Seminario Test {sufijo}",
        carrera_id=carrera.id,
        docente_id=docente.id,
        fecha_inicio=date.today() - timedelta(days=30),
        fecha_fin=date.today() + timedelta(days=30),
        activo=True,
    )
    db.add_all([cohorte, seminario])
    await db.flush()

    legajo = LegajoORM(
        id=uuid4(),
        numero_seguimiento=f"INS-TEST-{sufijo}",
        cohorte_id=cohorte.id,
        carrera_elegida=carrera.nombre,
        apellido="Perez",
        nombre="Juan",
        nacionalidad="Argentina",
        dni_pasaporte=f"35{sufijo}",
        telefono_movil="2215550000",
        correo_electronico=f"alumno_{sufijo}@utn.edu.ar",
        correo_alternativo=f"alt_{sufijo}@utn.edu.ar",
        domicilio="Calle 60 123",
        estado="ACTIVO",
        pais="Argentina",
        provincia="Buenos Aires",
        ciudad="La Plata",
        titulo_anterior="Ingeniero",
        universidad_anterior="UTN",
        forma_conocio_ofertas="Web",
        motivos_cursar="Formación",
    )
    db.add(legajo)
    await db.commit()

    return {
        "docente": docente,
        "otro_docente": otro_docente,
        "carrera": carrera,
        "cohorte": cohorte,
        "seminario": seminario,
        "legajo": legajo,
        "ids": {
            "docente": docente.id,
            "otro_docente": otro_docente.id,
            "carrera": carrera.id,
            "cohorte": cohorte.id,
            "seminario": seminario.id,
            "legajo": legajo.id,
        },
    }


async def limpiar_escenario(db, datos):
    ids = datos["ids"]
    await db.rollback()
    await db.execute(delete(AsistenciaClaseORM).where(AsistenciaClaseORM.seminario_id == ids["seminario"]))
    await db.execute(delete(InscripcionSeminarioORM).where(InscripcionSeminarioORM.seminario_id == ids["seminario"]))
    await db.execute(delete(SeminarioORM).where(SeminarioORM.id == ids["seminario"]))
    await db.execute(delete(LegajoORM).where(LegajoORM.id == ids["legajo"]))
    await db.execute(delete(CohorteORM).where(CohorteORM.id == ids["cohorte"]))
    await db.execute(delete(CarreraORM).where(CarreraORM.id == ids["carrera"]))
    await db.execute(
        delete(UsuarioORM).where(
            UsuarioORM.id.in_([ids["docente"], ids["otro_docente"]])
        )
    )
    await db.commit()


async def test_asistencia_idempotente_misma_fecha_en_db(db_real):
    datos = await crear_escenario_seminario(db_real)
    try:
        sem_id = datos["seminario"].id
        doc_id = datos["docente"].id
        leg_id = datos["legajo"].id
        fecha_1 = date.today() - timedelta(days=1)
        fecha_2 = date.today()

        await inscribir_alumno_seminario(sem_id, leg_id, None, doc_id, db_real)

        # 1er envío de fecha_1 (Presente)
        r1 = await registrar_asistencia_clase(sem_id, fecha_1, [leg_id], doc_id, db_real)
        assert r1[0].total_clases == 1
        assert r1[0].asistencias == 1
        assert r1[0].porcentaje_asistencia == 100.0

        # 2do envío idéntico de fecha_1 -> NO debe sumar 2 clases (idempotencia)
        r2 = await registrar_asistencia_clase(sem_id, fecha_1, [leg_id], doc_id, db_real)
        assert r2[0].total_clases == 1
        assert r2[0].asistencias == 1
        assert r2[0].porcentaje_asistencia == 100.0

        # 3er envío de fecha_1 cambiando a Ausente -> sigue siendo 1 clase total, 0 presentes
        r3 = await registrar_asistencia_clase(sem_id, fecha_1, [], doc_id, db_real)
        assert r3[0].total_clases == 1
        assert r3[0].asistencias == 0
        assert r3[0].porcentaje_asistencia == 0.0

        # Envío de fecha_2 distinta (Presente) -> ahora sí suma 2 clases totales (1/2 = 50%)
        r4 = await registrar_asistencia_clase(sem_id, fecha_2, [leg_id], doc_id, db_real)
        assert r4[0].total_clases == 2
        assert r4[0].asistencias == 1
        assert r4[0].porcentaje_asistencia == 50.0
    finally:
        await limpiar_escenario(db_real, datos)


async def test_asistencia_cero_clases_devuelve_none_en_db(db_real):
    datos = await crear_escenario_seminario(db_real)
    try:
        sem_id = datos["seminario"].id
        doc_id = datos["docente"].id
        leg_id = datos["legajo"].id

        await inscribir_alumno_seminario(sem_id, leg_id, None, doc_id, db_real)
        alumnos = await listar_alumnos_seminario(sem_id, doc_id, db_real)

        assert len(alumnos) == 1
        assert alumnos[0].asistencias == 0
        assert alumnos[0].total_clases == 0
        assert alumnos[0].porcentaje_asistencia is None
    finally:
        await limpiar_escenario(db_real, datos)


async def test_constraint_unico_asistencia_clase_en_postgres(db_real):
    datos = await crear_escenario_seminario(db_real)
    try:
        sem_id = datos["seminario"].id
        leg_id = datos["legajo"].id
        hoy = date.today()

        db_real.add(
            AsistenciaClaseORM(
                seminario_id=sem_id,
                legajo_id=leg_id,
                fecha=hoy,
                presente=True,
            )
        )
        await db_real.commit()

        db_real.add(
            AsistenciaClaseORM(
                seminario_id=sem_id,
                legajo_id=leg_id,
                fecha=hoy,
                presente=False,
            )
        )
        with pytest.raises(IntegrityError):
            await db_real.commit()
        await db_real.rollback()
    finally:
        await limpiar_escenario(db_real, datos)


async def test_constraint_unico_inscripcion_seminario_en_postgres(db_real):
    datos = await crear_escenario_seminario(db_real)
    try:
        sem_id = datos["seminario"].id
        leg_id = datos["legajo"].id

        db_real.add(InscripcionSeminarioORM(seminario_id=sem_id, legajo_id=leg_id))
        await db_real.commit()

        db_real.add(InscripcionSeminarioORM(seminario_id=sem_id, legajo_id=leg_id))
        with pytest.raises(IntegrityError):
            await db_real.commit()
        await db_real.rollback()
    finally:
        await limpiar_escenario(db_real, datos)


async def test_ownership_seminario_otro_docente_rechazado_en_db(db_real):
    datos = await crear_escenario_seminario(db_real)
    try:
        sem_id = datos["seminario"].id
        otro_doc_id = datos["otro_docente"].id
        leg_id = datos["legajo"].id

        # El docente ajeno no puede inscribir alumnos.
        with pytest.raises(HTTPException) as err_inscribir:
            await inscribir_alumno_seminario(
                sem_id, leg_id, None, otro_doc_id, db_real
            )
        assert err_inscribir.value.status_code == 403

        # El docente ajeno no puede registrar asistencias.
        with pytest.raises(HTTPException) as err_asistencia:
            await registrar_asistencia_clase(
                sem_id, date.today(), [leg_id], otro_doc_id, db_real
            )
        assert err_asistencia.value.status_code == 403

        # El docente ajeno no puede desvincular alumnos.
        with pytest.raises(HTTPException) as err_desvincular:
            await desvincular_alumno_seminario(
                sem_id, leg_id, otro_doc_id, db_real
            )
        assert err_desvincular.value.status_code == 403

        # El docente ajeno no puede registrar calificaciones.
        with pytest.raises(HTTPException) as err_calificar:
            await registrar_calificacion_seminario(
                sem_id, leg_id, 8.5, otro_doc_id, db_real
            )
        assert err_calificar.value.status_code == 403

        # El docente ajeno no puede anular calificaciones.
        with pytest.raises(HTTPException) as err_anular:
            await anular_calificacion_seminario(
                sem_id, leg_id, otro_doc_id, db_real
            )
        assert err_anular.value.status_code == 403

    finally:
        await limpiar_escenario(db_real, datos)


async def test_calificacion_y_recalculo_estado_br003_en_db(db_real):
    datos = await crear_escenario_seminario(db_real)
    try:
        sem_id = datos["seminario"].id
        doc_id = datos["docente"].id
        leg_id = datos["legajo"].id
        hoy = date.today()

        await inscribir_alumno_seminario(sem_id, leg_id, None, doc_id, db_real)

        # 3 presentes y 1 ausente -> 75%
        await registrar_asistencia_clase(sem_id, hoy - timedelta(days=3), [leg_id], doc_id, db_real)
        await registrar_asistencia_clase(sem_id, hoy - timedelta(days=2), [leg_id], doc_id, db_real)
        await registrar_asistencia_clase(sem_id, hoy - timedelta(days=1), [leg_id], doc_id, db_real)
        await registrar_asistencia_clase(sem_id, hoy, [], doc_id, db_real)

        calificado = await registrar_calificacion_seminario(sem_id, leg_id, 8.5, doc_id, db_real)
        assert calificado.porcentaje_asistencia == 75.0
        assert calificado.estado == "APROBADO"

        # Corregimos una clase previa a ausente -> baja a 50% y debe recalcularse a DESAPROBADO
        recalculado = await registrar_asistencia_clase(
            sem_id, hoy - timedelta(days=1), [], doc_id, db_real
        )
        assert recalculado[0].total_clases == 4
        assert recalculado[0].asistencias == 2
        assert recalculado[0].porcentaje_asistencia == 50.0
        assert recalculado[0].estado == "DESAPROBADO"
    finally:
        await limpiar_escenario(db_real, datos)


async def test_dos_envios_simultaneos_de_asistencia_cuentan_una_clase(base_cierre):
    import asyncio
    from sqlalchemy import func

    _, sesiones = base_cierre
    async with sesiones() as db:
        escenario = await crear_escenario_seminario(db)
        ids = escenario["ids"]
        await inscribir_alumno_seminario(ids["seminario"], ids["legajo"], None, ids["docente"], db)
    async def enviar():
        async with sesiones() as db:
            await registrar_asistencia_clase(ids["seminario"], date.today(),
                [ids["legajo"]], ids["docente"], db)
    await asyncio.gather(enviar(), enviar())
    async with sesiones() as db:
        inscripcion = await db.scalar(select(InscripcionSeminarioORM))
        assert inscripcion.total_clases == 1
        assert inscripcion.asistencias == 1
        assert await db.scalar(select(func.count()).select_from(AsistenciaClaseORM)) == 1
