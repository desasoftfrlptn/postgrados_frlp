"""Pruebas HTTP con PostgreSQL, en un esquema aislado por caso."""
import io
import os
from datetime import datetime, timezone
from uuid import uuid4

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from pypdf import PdfReader, PdfWriter
from sqlalchemy import func, select
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.schema import CreateSchema, DropSchema

from src.main import app
from src.shared.database.connection import Base, DB_SCHEMA
from src.shared.database.session import get_db
from src.shared.auth.jwt import crear_token_acceso
from src.shared.auth.orm_models import Usuario
from src.inscripcion.infrastructure.orm_models import AuditoriaLegajo, Cohorte, Legajo
from src.gestion_documental.infrastructure.orm_models import Documento
from src.gestion_documental.infrastructure import storage
from src.gestion_documental.application import services

pytestmark = [pytest.mark.asyncio, pytest.mark.integration]


@pytest_asyncio.fixture
async def entorno(monkeypatch, tmp_path):
    valor = os.getenv("TEST_DATABASE_URL")
    if not valor:
        pytest.skip("Requiere TEST_DATABASE_URL apuntando a fenix_postgrado_test")
    url = make_url(valor)
    if url.database != "fenix_postgrado_test" or url.query:
        pytest.fail("La base debe ser fenix_postgrado_test, sin parametros")
    schema = "test_api_" + uuid4().hex
    engine = create_async_engine(url.set(drivername="postgresql+asyncpg"),
        execution_options={"schema_translate_map": {DB_SCHEMA: schema}})
    monkeypatch.setenv("JWT_SECRET", "secreto-exclusivo-de-pruebas-api-1234567890")
    monkeypatch.setattr(storage, "STORAGE_ROOT", tmp_path)
    monkeypatch.setattr(services, "STORAGE_ROOT", tmp_path)
    # El antivirus se prueba por separado y en la verificacion real con ClamAV.
    monkeypatch.setattr(storage, "analizar_con_antivirus", lambda _: None)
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
                async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test/api/v1") as client:
                    yield client, db, tmp_path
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


async def usuario(db, rol="coordinador"):
    obj = Usuario(id=uuid4(), nombre="Usuario de prueba", email=f"{uuid4().hex}@example.com",
                  password_hash="sin-login", rol=rol, activo=True)
    db.add(obj)
    await db.commit()
    return obj


def auth(user):
    return {"Authorization": "Bearer " + crear_token_acceso(user.id)}


async def cohorte(db, anio=2026):
    obj = Cohorte(id=uuid4(), anio=anio, nombre=f"Cohorte {uuid4().hex}",
                  inscripcion_abierta=True, fecha_inicio=None)
    db.add(obj)
    await db.commit()
    return obj


async def legajo(db, cohorte_id, *, owner=None, estado="PENDIENTE", carrera="Maestria", semaforo="VERDE"):
    obj = Legajo(id=uuid4(), cohorte_id=cohorte_id, dni="12345678", apellido="Prueba", nombre="API",
        email=f"{uuid4().hex}@example.com", usuario_id=owner, telefono_movil="123456",
        domicilio_direccion="Calle 1", domicilio_ciudad="La Plata", domicilio_provincia="Buenos Aires",
        domicilio_pais="Argentina", titulo_grado="Licenciatura", carrera_elegida="Maestria en Sistemas",
        motivacion="Solicitud ficticia para verificar endpoints contra una base de prueba aislada.",
        tipo_carrera=carrera, solicita_beca=False, estado=estado, semaforo=semaforo, semaforo_manual=False)
    db.add(obj)
    await db.commit()
    return obj


async def test_cpr_consulta_minima_sin_ampliar_otros_permisos(entorno):
    client, db, carpeta = entorno
    c = await cohorte(db)
    l = await legajo(db, c.id, estado="ACTIVO", semaforo="ROJO")
    archivo = await documento(db, l.id, carpeta)
    cpr = await usuario(db, "cpr")
    coordinador = await usuario(db, "coordinador")
    docente = await usuario(db, "docente")
    cabecera = auth(cpr)
    campos = {"id", "numero_legajo", "nombre", "apellido", "cohorte_id", "carrera_elegida", "tipo_carrera", "estado"}

    lista = await client.get("legajos", headers=cabecera)
    assert lista.status_code == 200
    assert set(lista.json()["data"][0]) == campos
    detalle = await client.get(f"legajos/{l.id}", headers=cabecera)
    assert detalle.status_code == 200
    assert set(detalle.json()) == campos
    assert (await client.get("legajos?dni=12345678", headers=cabecera)).status_code == 403
    assert (await client.get("legajos?solicita_beca=true", headers=cabecera)).status_code == 403
    assert (await client.get("legajos")).status_code == 401
    assert (await client.get(f"legajos/{l.id}")).status_code == 401
    assert (await client.get("legajos", headers=auth(docente))).status_code == 403
    assert (await client.get(f"legajos/{l.id}", headers=auth(docente))).status_code == 403
    assert "dni" in (await client.get(f"legajos/{l.id}", headers=auth(coordinador))).json()
    assert "dni" in (await client.get("legajos", headers=auth(coordinador))).json()["data"][0]

    assert (await client.get(f"legajos/{l.id}/exportar-pdf", headers=cabecera)).status_code == 403
    assert (await client.get(f"legajos/{l.id}/documentos", headers=cabecera)).status_code == 403
    assert (await client.get(f"documentos/{archivo.id}/download", headers=cabecera)).status_code == 403
    assert (await client.patch(f"legajos/{l.id}/documentos/{archivo.id}", headers=cabecera,
                               json={"accion": "APROBAR"})).status_code == 403
    assert (await client.get("legajos/exportar", headers=cabecera)).status_code == 403
    assert (await client.patch(f"legajos/{l.id}/estado", headers=cabecera,
                               json={"estado": "BAJA", "comentario": "prueba"})).status_code == 403
    assert (await client.patch(f"legajos/{l.id}", headers=cabecera, json={"nombre": "Otro"})).status_code == 405
    assert (await client.delete(f"legajos/{l.id}", headers=cabecera)).status_code == 405
    await db.refresh(l)
    assert l.estado == "ACTIVO" and l.nombre == "API"
    assert await db.scalar(select(func.count()).select_from(AuditoriaLegajo).where(AuditoriaLegajo.legajo_id == l.id)) == 0

    trabajo = {"tipo": "Maestria", "titulo": "Tesis", "director": "Directora",
               "fecha_cpr": "2026-11-01", "numero_resolucion": "123"}
    alta = await client.post(f"legajos/{l.id}/trabajo-final", headers=cabecera, json=trabajo)
    assert alta.status_code == 201
    consulta = await client.get(f"legajos/{l.id}/trabajo-final", headers=cabecera)
    assert consulta.status_code == 200 and consulta.json()["titulo"] == "Tesis"
    cambio = await client.patch(f"trabajos-finales/{alta.json()['id']}", headers=cabecera, json={"titulo": "Tesis actualizada"})
    assert cambio.status_code == 200 and cambio.json()["titulo"] == "Tesis actualizada"
    consulta = await client.get(f"legajos/{l.id}/trabajo-final", headers=cabecera)
    assert consulta.status_code == 200 and consulta.json()["titulo"] == "Tesis actualizada"
    semaforo = await client.get(f"legajos/{l.id}/semaforo", headers=auth(coordinador))
    assert semaforo.status_code == 200 and semaforo.json() == {"semaforo": "ROJO", "semaforo_manual": False}
    riesgo = await client.get("graduacion/en-riesgo", headers=auth(coordinador))
    assert riesgo.status_code == 200 and [item["id"] for item in riesgo.json()["data"]] == [str(l.id)]


async def test_riesgo_paginacion_filtros_y_datos_persistidos(entorno):
    client, db, _ = entorno
    primera = await cohorte(db)
    segunda = await cohorte(db)
    coordinador = await usuario(db, "coordinador")
    cpr = await usuario(db, "cpr")
    rojos = []
    for indice in range(5):
        item = await legajo(db, primera.id if indice < 4 else segunda.id,
                            carrera="Doctorado" if indice == 3 else "Maestria", semaforo="ROJO")
        item.apellido = f"Prueba {indice}"
        rojos.append(item)
    verde = await legajo(db, primera.id, semaforo="VERDE")
    await db.commit()
    headers = auth(coordinador)
    ids = []
    for page in (1, 2, 3):
        r = await client.get(f"graduacion/en-riesgo?page={page}&limit=2", headers=headers)
        assert r.status_code == 200
        assert (r.json()["total"], r.json()["pages"], r.json()["page"]) == (5, 3, page)
        ids.extend(item["id"] for item in r.json()["data"])
    assert len(ids) == len(set(ids)) == 5
    assert set(ids) == {str(item.id) for item in rojos}
    assert str(verde.id) not in ids

    filtro = await client.get(f"graduacion/en-riesgo?cohorte_id={primera.id}&tipo_carrera=Doctorado", headers=headers)
    assert filtro.status_code == 200
    assert filtro.json()["total"] == 1 and filtro.json()["data"][0]["id"] == str(rojos[3].id)
    vacio = await client.get(f"graduacion/en-riesgo?cohorte_id={segunda.id}&tipo_carrera=Doctorado", headers=headers)
    assert vacio.json()["data"] == [] and vacio.json()["pages"] == 0
    assert (await client.get("graduacion/en-riesgo")).status_code == 401
    assert (await client.get("graduacion/en-riesgo", headers=auth(cpr))).status_code == 403

    rojos[0].semaforo = "VERDE"
    await db.commit()
    actualizado = await client.get("graduacion/en-riesgo", headers=headers)
    assert actualizado.json()["total"] == 4
    assert str(rojos[0].id) not in {item["id"] for item in actualizado.json()["data"]}


async def documento(db, legajo_id, carpeta):
    archivo = carpeta / (uuid4().hex + ".pdf")
    writer = PdfWriter(); writer.add_blank_page(width=595, height=842)
    buffer = io.BytesIO(); writer.write(buffer); archivo.write_bytes(buffer.getvalue())
    obj = Documento(id=uuid4(), legajo_id=legajo_id, tipo="DNI", path_storage=archivo.name,
        nombre_original="dni.pdf", checksum_sha256="0" * 64, tamanio_bytes=archivo.stat().st_size,
        estado="PENDIENTE_REVISION", fecha_subida=datetime.now(timezone.utc))
    db.add(obj)
    await db.commit()
    return obj


async def seguimiento(client, staff, legajo_id):
    response = await client.post("accesos", headers=auth(staff), json={
        "tipo": "SEGUIMIENTO", "legajo_id": str(legajo_id), "duracion_dias": 1})
    assert response.status_code == 201, response.text
    from urllib.parse import parse_qs, urlparse
    token = parse_qs(urlparse(response.json()["url"]).query)["token"][0]
    response = await client.post("accesos/intercambiar", json={"token": token})
    assert response.status_code == 200


async def test_detalle_cohorte_y_404(entorno):
    client, db, _ = entorno
    c = await cohorte(db)
    response = await client.get(f"cohortes/{c.id}")
    assert response.status_code == 200
    assert response.json()["id"] == str(c.id)
    assert response.json()["abierta"] is True
    assert (await client.get(f"cohortes/{uuid4()}")).status_code == 404
    assert (await client.get("cohortes/no-es-uuid")).status_code == 422


async def test_estadisticas_agrega_filtros_y_cohortes_vacias(entorno):
    client, db, _ = entorno
    staff = await usuario(db)
    cs = [await cohorte(db, anio) for anio in [2025, 2026, 2027, 2028]]
    await legajo(db, cs[1].id, estado="ACTIVO", semaforo="ROJO")
    await legajo(db, cs[1].id, estado="GRADUADO")
    await legajo(db, cs[1].id, estado="BAJA", carrera="Doctorado")
    await legajo(db, cs[1].id, estado="BORRADOR")
    response = await client.get("estadisticas/cohortes", headers=auth(staff))
    assert response.status_code == 200, response.text
    data = response.json()
    assert [c["anio"] for c in data] == [2028, 2027, 2026]
    assert all(data[0][k] == 0 for k in ["total_inscriptos", "activos", "graduados", "en_riesgo", "dados_de_baja"])
    assert data[2] == {"cohorte_id": str(cs[1].id), "cohorte_nombre": cs[1].nombre, "anio": 2026,
        "total_inscriptos": 3, "activos": 1, "graduados": 1, "en_riesgo": 1, "dados_de_baja": 1}
    filtrada = await client.get("estadisticas/cohortes?tipo_carrera=Doctorado", headers=auth(staff))
    assert filtrada.status_code == 200
    assert filtrada.json()[2]["total_inscriptos"] == 1
    assert filtrada.json()[2]["dados_de_baja"] == 1
    assert filtrada.json()[2]["activos"] == 0
    assert (await client.get("estadisticas/cohortes?tipo_carrera=Invalida", headers=auth(staff))).status_code == 422


async def test_estadisticas_requiere_coordinador(entorno):
    client, db, _ = entorno
    assert (await client.get("estadisticas/cohortes")).status_code == 401
    student = await usuario(db, "estudiante")
    assert (await client.get("estadisticas/cohortes", headers=auth(student))).status_code == 403


async def test_listado_documental_permisos_y_no_expone_storage(entorno):
    client, db, carpeta = entorno
    staff = await usuario(db)
    owner = await usuario(db, "estudiante")
    other = await usuario(db, "estudiante")
    c = await cohorte(db)
    l = await legajo(db, c.id, owner=owner.id)
    d = await documento(db, l.id, carpeta)
    path = f"legajos/{l.id}/documentos"
    assert (await client.get(path)).status_code == 401
    assert (await client.get(path, headers=auth(other))).status_code == 403
    assert (await client.get(path, headers={"Authorization": "Bearer invalido"})).status_code == 401
    for user in [staff, owner]:
        response = await client.get(path, headers=auth(user))
        assert response.status_code == 200
        assert response.json()[0]["id"] == str(d.id)
        assert "path_storage" not in response.json()[0]
        assert "checksum_sha256" not in response.json()[0]
        download = await client.get(f"documentos/{d.id}/download", headers=auth(user))
        assert download.status_code == 200
        assert download.headers["content-type"] == "application/pdf"
    await seguimiento(client, staff, l.id)
    assert (await client.get(path)).status_code == 200
    otro = await legajo(db, c.id)
    assert (await client.get(f"legajos/{otro.id}/documentos")).status_code == 403
    assert (await client.get(f"legajos/{uuid4()}/documentos", headers=auth(staff))).status_code == 404


async def test_revision_valida_rol_motivo_y_pertenencia(entorno):
    client, db, carpeta = entorno
    staff = await usuario(db)
    student = await usuario(db, "estudiante")
    c = await cohorte(db)
    l = await legajo(db, c.id, owner=student.id)
    otro = await legajo(db, c.id)
    d = await documento(db, l.id, carpeta)
    path = f"legajos/{l.id}/documentos/{d.id}"
    datos = {"accion": "OBSERVAR", "motivo": "  Falta una pagina  "}
    assert (await client.patch(path, json=datos)).status_code == 401
    assert (await client.patch(path, json=datos, headers=auth(student))).status_code == 403
    for payload in [{"accion":"OBSERVAR"}, {"accion":"MARCAR_FALTANTE","motivo":"  "},
                    {"accion":"INVALIDA"}, {"accion":"OBSERVAR","motivo":"x"*2001}]:
        assert (await client.patch(path, json=payload, headers=auth(staff))).status_code == 422
    assert (await client.patch(f"legajos/{otro.id}/documentos/{d.id}", json=datos, headers=auth(staff))).status_code == 404
    response = await client.patch(path, json=datos, headers=auth(staff))
    assert response.status_code == 200, response.text
    assert response.json()["estado"] == "OBSERVADO"
    assert response.json()["motivo_observacion"] == "Falta una pagina"
    assert l.estado == "PENDIENTE"
    assert (await db.scalar(select(func.count()).select_from(AuditoriaLegajo))) == 1
    audit = (await db.scalars(select(AuditoriaLegajo))).one()
    assert audit.usuario_email == staff.email and str(d.id) in audit.comentario
    response = await client.patch(path, json={"accion":"APROBAR"}, headers=auth(staff))
    assert response.status_code == 200
    assert response.json()["estado"] == "APROBADO" and response.json()["motivo_observacion"] is None


async def test_faltante_y_reemplazo_conservan_historial_y_pdf(entorno):
    client, db, carpeta = entorno
    staff = await usuario(db)
    c = await cohorte(db)
    l = await legajo(db, c.id)
    d = await documento(db, l.id, carpeta)
    path = f"legajos/{l.id}/documentos"
    response = await client.patch(path+f"/{d.id}", headers=auth(staff),
        json={"accion":"MARCAR_FALTANTE", "motivo":"Adjuntar ambas caras"})
    assert response.status_code == 200
    assert response.json()["estado"] == "FALTANTE"
    assert (carpeta / d.path_storage).is_file()
    await seguimiento(client, staff, l.id)
    assert (await client.get(path)).json()[0]["estado"] == "FALTANTE"
    contenido = (carpeta/d.path_storage).read_bytes()
    response = await client.post(path, data={"tipo":"DNI"}, files={"file":("nuevo.pdf", contenido, "application/pdf")})
    assert response.status_code == 201, response.text
    nuevo = response.json()
    assert nuevo["id"] != str(d.id) and nuevo["estado"] == "PENDIENTE_REVISION"
    listado = (await client.get(path)).json()
    assert len(listado) == 1 and listado[0]["id"] == nuevo["id"]
    assert await db.scalar(select(func.count()).select_from(Documento)) == 2
    assert (await client.get(f"documentos/{d.id}/download")).status_code == 200
    assert (await client.patch(path+f"/{d.id}", headers=auth(staff), json={"accion":"APROBAR"})).status_code == 409


async def test_exportar_pdf_con_datos_reales_y_permisos(entorno):
    client, db, carpeta = entorno
    staff = await usuario(db)
    owner = await usuario(db, "estudiante")
    otro = await usuario(db, "estudiante")
    c = await cohorte(db)
    l = await legajo(db, c.id, owner=owner.id)
    l.apellido = "Muñoz & Hijos <API>"
    await db.commit()
    d = await documento(db, l.id, carpeta)
    from src.seguimiento_graduacion.infrastructure.orm_models import TrabajoFinal
    db.add(TrabajoFinal(id=uuid4(), legajo_id=l.id, tipo="Maestria", titulo="Proyecto final de prueba",
        director="Directora de prueba", codirector=None, fecha_cpr=datetime.now(timezone.utc).date(),
        numero_resolucion="RES-123", creado_por=staff.email))
    await db.commit()
    path = f"legajos/{l.id}/exportar-pdf"
    assert (await client.get(path)).status_code == 401
    assert (await client.get(path, headers=auth(otro))).status_code == 403
    assert (await client.get(f"legajos/{uuid4()}/exportar-pdf", headers=auth(staff))).status_code == 404
    for user in [staff, owner]:
        response = await client.get(path, headers=auth(user))
        assert response.status_code == 200, response.text
        assert response.headers["content-type"] == "application/pdf"
        assert response.headers["cache-control"] == "no-store"
        assert f"legajo-{l.id}.pdf" in response.headers["content-disposition"]
        assert response.content.startswith(b"%PDF-")
        pdf = PdfReader(io.BytesIO(response.content))
        texto = "\n".join(p.extract_text() for p in pdf.pages)
        assert "Muñoz & Hijos <API>" in texto
        assert l.email in texto and l.dni in texto and c.nombre in texto
        assert "dni.pdf" in texto and "PENDIENTE_REVISION" in texto
        assert "Proyecto final de prueba" in texto and "RES-123" in texto
        assert d.path_storage not in texto
        assert len(pdf.pages) >= 1
    assert await db.scalar(select(func.count()).select_from(AuditoriaLegajo)) == 0


async def test_exportar_pdf_sin_documentos_y_con_observacion_extensa(entorno):
    client, db, carpeta = entorno
    staff = await usuario(db)
    c = await cohorte(db)
    l = await legajo(db, c.id)
    path = f"legajos/{l.id}/exportar-pdf"
    response = await client.get(path, headers=auth(staff))
    assert response.status_code == 200
    assert "No hay documentos cargados" in "\n".join(p.extract_text() for p in PdfReader(io.BytesIO(response.content)).pages)
    d = await documento(db, l.id, carpeta)
    d.estado = "OBSERVADO"
    d.motivo_observacion = "Linea de observacion\n" * 90
    await db.commit()
    response = await client.get(path, headers=auth(staff))
    assert response.status_code == 200
    assert len(PdfReader(io.BytesIO(response.content)).pages) > 1


async def test_enlaces_generados_solo_por_coordinador_y_sesion_autorizada(entorno):
    from urllib.parse import urlparse, parse_qs
    client, db, _ = entorno
    staff = await usuario(db)
    student = await usuario(db, "estudiante")
    c = await cohorte(db)
    datos = {"tipo":"INSCRIPCION", "cohorte_id":str(c.id), "duracion_dias":7, "usos_maximos":1}
    assert (await client.post("accesos", json=datos)).status_code == 401
    assert (await client.post("accesos", headers=auth(student), json=datos)).status_code == 403
    response = await client.post("accesos", headers=auth(staff), json=datos)
    assert response.status_code == 201, response.text
    creado = response.json()
    assert creado["tipo"] == "INSCRIPCION" and "/inscripcion?token=" in creado["url"]
    token = parse_qs(urlparse(creado["url"]).query)["token"][0]
    assert (await client.post("accesos/intercambiar", json={"token":token})).status_code == 200
    response = await client.get("accesos/sesion")
    assert response.json() == {"tipo":"INSCRIPCION", "cohorte_id":str(c.id), "legajo_id":None}
    # Consultar la sesion no vuelve a consumir el enlace de un solo uso.
    assert (await client.get("accesos/sesion")).status_code == 200
    assert (await client.post("accesos/intercambiar", json={"token":token})).status_code == 401
    l = await legajo(db, c.id)
    await seguimiento(client, staff, l.id)
    assert (await client.get("accesos/sesion")).json() == {"tipo":"SEGUIMIENTO", "cohorte_id":None, "legajo_id":str(l.id)}
    assert (await client.get("accesos/legajo")).json()["id"] == str(l.id)


async def test_periodo_vigente_respeta_cohorte_del_enlace(entorno):
    from datetime import date, timedelta
    from src.inscripcion.infrastructure.orm_models import PeriodoInscripcion
    client, db, _ = entorno
    primera, segunda = await cohorte(db), await cohorte(db)
    hoy = date.today()
    db.add_all([PeriodoInscripcion(cohorte_id=primera.id, fecha_abre=hoy-timedelta(days=10), fecha_cierra=hoy+timedelta(days=10)),
                PeriodoInscripcion(cohorte_id=segunda.id, fecha_abre=hoy-timedelta(days=1), fecha_cierra=hoy+timedelta(days=20))])
    await db.commit()
    assert (await client.get("periodos/vigente")).json()["cohorte_id"] == str(segunda.id)
    response = await client.get("periodos/vigente", params={"cohorte_id":str(primera.id)})
    assert response.status_code == 200
    assert response.json()["cohorte_id"] == str(primera.id)
    assert response.json()["abierto"] is True
    assert (await client.get("periodos/vigente", params={"cohorte_id":str(uuid4())})).json()["abierto"] is False
