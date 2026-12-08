"""API del Módulo D: dashboard, filtro por tipo de carrera y exportación a Excel."""
from io import BytesIO
from openpyxl import load_workbook


async def test_dashboard_sin_token_da_401(cliente, oferta):
    assert (await cliente.get("/analytics/dashboard")).status_code == 401
    assert (await cliente.get("/analytics/exportar")).status_code == 401


async def test_metricas_de_cohorte_inexistente_da_404(cliente, cabeceras, oferta):
    r = await cliente.get("/analytics/cohortes/no-existe", headers=cabeceras["DIRECCION"])
    assert r.status_code == 404


async def test_metricas_de_una_cohorte(cliente, cabeceras, oferta, inscribir):
    await inscribir(dni="33000001", activo=True)
    cohortes = (await cliente.get("/cohortes")).json()
    r = await cliente.get(f"/analytics/cohortes/{cohortes[0]['id']}", headers=cabeceras["COORDINADOR"])
    assert r.status_code == 200, r.text
    assert r.json()["cohorte_id"] == cohortes[0]["id"]


async def test_excel_tiene_las_tres_hojas_y_el_filtro(cliente, cabeceras, oferta):
    r = await cliente.get("/analytics/exportar?tipo_carrera=Maestria", headers=cabeceras["DIRECCION"])
    libro = load_workbook(BytesIO(r.content))
    assert libro.sheetnames == ["Resumen", "Cohortes", "Metadatos"]
    valores = {fila[0].value: fila[1].value for fila in libro["Metadatos"].iter_rows(min_row=2)}
    assert valores["Filtros aplicados"] == "Tipo de carrera: Maestria"


async def legajo_activo(cliente, cabeceras, inscribir, **kwargs):
    _token, legajo_id = await inscribir(**kwargs)
    for accion in ("revisar", "aprobar", "matricular"):
        r = await cliente.post(f"/legajos/{legajo_id}/{accion}", headers=cabeceras["COORDINADOR"])
        assert r.status_code == 200, r.text
    return legajo_id


async def test_dashboard_y_filtro_por_tipo_de_carrera(cliente, cabeceras, oferta, inscribir):
    # Un activo en Maestría (carrera 0) y otro en Especialización (carrera 1)
    await legajo_activo(cliente, cabeceras, inscribir, dni="31000001", carrera=0)
    await legajo_activo(cliente, cabeceras, inscribir, dni="31000002", carrera=1)

    r = await cliente.get("/analytics/dashboard", headers=cabeceras["DIRECCION"])
    assert r.status_code == 200, r.text
    total = r.json()["total_inscriptos"]
    assert total >= 2
    assert set(r.json()["por_tipo_carrera"]) >= {"Maestria", "Especializacion"}

    r = await cliente.get("/analytics/dashboard?tipo_carrera=Maestria", headers=cabeceras["COORDINADOR"])
    assert r.status_code == 200, r.text
    assert set(r.json()["por_tipo_carrera"]) == {"Maestria"}
    assert r.json()["total_inscriptos"] < total

    # Valor inválido y rol sin permiso
    assert (await cliente.get("/analytics/dashboard?tipo_carrera=Otra", headers=cabeceras["DIRECCION"])).status_code == 422
    assert (await cliente.get("/analytics/dashboard", headers=cabeceras["CPR"])).status_code == 403


async def test_exportar_dashboard_es_excel_con_filtros(cliente, cabeceras, oferta):
    r = await cliente.get("/analytics/exportar?tipo_carrera=Doctorado", headers=cabeceras["DIRECCION"])
    assert r.status_code == 200, r.text
    assert "spreadsheetml" in r.headers["content-type"]
    assert r.content[:2] == b"PK"


async def test_rechazados_no_cuentan_como_desgranamiento(cliente, cabeceras, oferta, inscribir):
    coord = cabeceras["COORDINADOR"]
    await inscribir(dni="32000001", activo=True)
    _t, abandona = await inscribir(dni="32000002", activo=True)
    r = await cliente.post(f"/legajos/{abandona}/baja", json={"motivo": "Pidió la baja por mudanza"}, headers=coord)
    assert r.status_code == 200, r.text
    _t, rechazado = await inscribir(dni="32000003")
    assert (await cliente.post(f"/legajos/{rechazado}/revisar", headers=coord)).status_code == 200
    r = await cliente.post(
        f"/legajos/{rechazado}/rechazar", json={"motivo": "No cumple con el título requerido"}, headers=coord
    )
    assert r.status_code == 200, r.text

    datos = (await cliente.get("/analytics/dashboard", headers=coord)).json()
    assert datos["bajas"] == 1                  # el rechazado no es una baja
    assert datos["desgranamiento_pct"] == 50.0  # 1 abandono sobre 2 matriculados
    assert datos["retencion_pct"] == 50.0