"""API del Módulo B: alta de seminarios, inscripción de estudiantes y notas finales."""
DOCENTE = "docente@fenix.test"


async def _crear_seminario(cliente, cabeceras, carrera_id, **cambios):
    datos = {
        "carrera_id": carrera_id,
        "nombre": "Metodología de investigación",
        "codigo": "MET-01",
        "horas_catedra": 60,
        "docente_email": DOCENTE,
    }
    datos.update(cambios)
    r = await cliente.post("/seminarios/", json=datos, headers=cabeceras["COORDINADOR"])
    assert r.status_code == 201, r.text
    return r.json()


async def test_ciclo_completo_de_un_seminario(cliente, cabeceras, oferta, inscribir):
    """Crear → inscribir → cargar nota → ver el progreso que usa el semáforo."""
    coord = cabeceras["COORDINADOR"]
    seminario = await _crear_seminario(cliente, cabeceras, oferta["carreras"][0])
    _token, legajo_id = await inscribir(activo=True)

    r = await cliente.post(
        f"/seminarios/{seminario['id']}/estudiantes", json={"legajo_id": legajo_id}, headers=coord
    )
    assert r.status_code == 201, r.text
    assert r.json()["estado"] == "CURSANDO"

    r = await cliente.get(f"/seminarios/{seminario['id']}/estudiantes", headers=coord)
    assert r.status_code == 200
    assert len(r.json()) == 1
    assert r.json()[0]["estado"] == "CURSANDO"
    assert r.json()[0]["nota_final"] is None

    assert (
        await cliente.patch(
            f"/seminarios/{seminario['id']}/notas",
            json={"notas": [{"legajo_id": legajo_id, "nota": 8.5}]},
            headers=cabeceras["DIRECCION"],
        )
    ).status_code == 403

    r = await cliente.patch(
        f"/seminarios/{seminario['id']}/notas",
        json={"notas": [{"legajo_id": legajo_id, "nota": 8.5}]},
        headers=cabeceras["DOCENTE"],
    )
    assert r.status_code == 200, r.text
    assert r.json()[0]["estado"] == "APROBADO"
    assert r.json()[0]["nota_final"] == 8.5

    r = await cliente.get(f"/seminarios/progreso?legajo_id={legajo_id}", headers=coord)
    assert r.status_code == 200
    assert r.json() == {"obligatorios_total": 1, "aprobados": 1, "adeudados": 0}


async def test_nota_menor_a_4_desaprobe_el_seminario(cliente, cabeceras, oferta, inscribir):
    seminario = await _crear_seminario(cliente, cabeceras, oferta["carreras"][0])
    _token, legajo_id = await inscribir(activo=True)
    await cliente.post(
        f"/seminarios/{seminario['id']}/estudiantes", json={"legajo_id": legajo_id},
        headers=cabeceras["COORDINADOR"],
    )

    r = await cliente.patch(
        f"/seminarios/{seminario['id']}/notas",
        json={"notas": [{"legajo_id": legajo_id, "nota": 3.9}]},
        headers=cabeceras["DOCENTE"],
    )
    assert r.status_code == 200, r.text
    assert r.json()[0]["estado"] == "DESAPROBADO"

    r = await cliente.get(
        f"/seminarios/progreso?legajo_id={legajo_id}", headers=cabeceras["COORDINADOR"]
    )
    assert r.json() == {"obligatorios_total": 1, "aprobados": 0, "adeudados": 1}


async def test_solo_conduccion_puede_crear_seminarios(cliente, cabeceras, oferta):
    datos = {
        "carrera_id": oferta["carreras"][0], "nombre": "Optativa", "codigo": "OPT-01",
        "horas_catedra": 30,
    }
    assert (
        await cliente.post("/seminarios/", json=datos, headers=cabeceras["DOCENTE"])
    ).status_code == 403
    assert (
        await cliente.post("/seminarios/", json=datos, headers=cabeceras["CPR"])
    ).status_code == 403
    assert (
        await cliente.post("/seminarios/", json=datos, headers=cabeceras["DIRECCION"])
    ).status_code == 403
    assert (
        await cliente.post("/seminarios/", json={**datos, "codigo": "OPT-02"},
                           headers=cabeceras["COORDINADOR"])
    ).status_code == 201


async def test_docente_solo_gestiona_su_propio_seminario(cliente, cabeceras, oferta, inscribir):
    propio = await _crear_seminario(cliente, cabeceras, oferta["carreras"][0])
    ajeno = await _crear_seminario(
        cliente, cabeceras, oferta["carreras"][0],
        codigo="MET-02", docente_email="otro_docente@fenix.test",
    )
    _token, legajo_id = await inscribir(activo=True)

    assert (
        await cliente.get(f"/seminarios/{propio['id']}/estudiantes", headers=cabeceras["DOCENTE"])
    ).status_code == 200
    assert (
        await cliente.get(f"/seminarios/{ajeno['id']}/estudiantes", headers=cabeceras["DOCENTE"])
    ).status_code == 403

    r = await cliente.post(
        f"/seminarios/{ajeno['id']}/estudiantes", json={"legajo_id": legajo_id},
        headers=cabeceras["COORDINADOR"],
    )
    assert r.status_code == 201
    # El docente ajeno tampoco puede cargar notas en ese seminario
    r = await cliente.patch(
        f"/seminarios/{ajeno['id']}/notas",
        json={"notas": [{"legajo_id": legajo_id, "nota": 7}]},
        headers=cabeceras["DOCENTE"],
    )
    assert r.status_code == 403


async def test_avance_del_alumno_con_el_token(cliente, cabeceras, oferta, inscribir):
    """El aspirante ve su carga académica con el token de su link, sin login."""
    seminario = await _crear_seminario(cliente, cabeceras, oferta["carreras"][0])
    token, legajo_id = await inscribir(activo=True)
    await cliente.post(
        f"/seminarios/{seminario['id']}/estudiantes", json={"legajo_id": legajo_id},
        headers=cabeceras["COORDINADOR"],
    )
    await cliente.patch(
        f"/seminarios/{seminario['id']}/notas",
        json={"notas": [{"legajo_id": legajo_id, "nota": 9}]},
        headers=cabeceras["DOCENTE"],
    )

    r = await cliente.get(f"/inscripciones/{token}/avance")
    assert r.status_code == 200, r.text
    avance = r.json()
    assert avance["legajo_id"] == legajo_id
    assert avance["progreso"] == {"obligatorios_total": 1, "aprobados": 1, "adeudados": 0}
    assert avance["seminarios"][0]["estado"] == "APROBADO"
    assert avance["seminarios"][0]["nota_final"] == 9.0
    assert avance["semaforo"] == "VERDE"
    assert avance["trabajo_final"] is None

    assert (await cliente.get("/inscripciones/no-existe/avance")).status_code == 404


async def test_docente_solo_ve_sus_seminarios(cliente, cabeceras, oferta):
    """El listado del portal docente trae solo los seminarios donde está asignado."""
    propio = await _crear_seminario(cliente, cabeceras, oferta["carreras"][0])
    ajeno = await _crear_seminario(
        cliente, cabeceras, oferta["carreras"][1],
        codigo="GER-01", nombre="Gerencia de proyectos", docente_email="otro_docente@fenix.test",
    )

    r = await cliente.get("/seminarios/", headers=cabeceras["DOCENTE"])
    assert r.status_code == 200
    codigos = [s["codigo"] for s in r.json()]
    assert propio["codigo"] in codigos
    assert ajeno["codigo"] not in codigos

    # El parámetro no le permite mirar los de otro docente
    r = await cliente.get(
        "/seminarios/?docente_email=otro_docente@fenix.test", headers=cabeceras["DOCENTE"]
    )
    assert [s["codigo"] for s in r.json()] == [propio["codigo"]]

    # Conducción sí puede filtrar por el docente que quiera
    r = await cliente.get(
        "/seminarios/?docente_email=otro_docente@fenix.test", headers=cabeceras["COORDINADOR"]
    )
    assert [s["codigo"] for s in r.json()] == [ajeno["codigo"]]


async def test_errores_de_seminarios(cliente, cabeceras, oferta, inscribir):
    coord = cabeceras["COORDINADOR"]

    # Carrera inexistente
    r = await cliente.post(
        "/seminarios/",
        json={"carrera_id": "00000000-0000-0000-0000-000000000000", "nombre": "X",
              "codigo": "X-01", "horas_catedra": 10},
        headers=coord,
    )
    assert r.status_code == 404

    seminario = await _crear_seminario(cliente, cabeceras, oferta["carreras"][0])

    # Código duplicado
    r = await cliente.post(
        "/seminarios/",
        json={"carrera_id": oferta["carreras"][0], "nombre": "Otra", "codigo": "MET-01",
              "horas_catedra": 10},
        headers=coord,
    )
    assert r.status_code == 409

    # Seminario inexistente
    assert (
        await cliente.get("/seminarios/00000000-0000-0000-0000-000000000000", headers=coord)
    ).status_code == 404

    # Legajo inexistente
    r = await cliente.post(
        f"/seminarios/{seminario['id']}/estudiantes",
        json={"legajo_id": "00000000-0000-0000-0000-000000000000"}, headers=coord,
    )
    assert r.status_code == 404

    # Doble inscripción del mismo legajo
    _token, legajo_id = await inscribir(activo=True)
    url = f"/seminarios/{seminario['id']}/estudiantes"
    assert (await cliente.post(url, json={"legajo_id": legajo_id}, headers=coord)).status_code == 201
    assert (await cliente.post(url, json={"legajo_id": legajo_id}, headers=coord)).status_code == 409

    # Nota para un legajo que no está inscripto
    r = await cliente.patch(
        f"/seminarios/{seminario['id']}/notas",
        json={"notas": [{"legajo_id": "00000000-0000-0000-0000-000000000000", "nota": 8}]},
        headers=coord,
    )
    assert r.status_code == 404

    # Notas fuera de rango (schema) y con dos decimales (dominio)
    _token2, legajo2 = await inscribir(dni="35222112", activo=True)
    await cliente.post(url, json={"legajo_id": legajo2}, headers=coord)
    for nota in (11, 4.55):
        r = await cliente.patch(
            f"/seminarios/{seminario['id']}/notas",
            json={"notas": [{"legajo_id": legajo2, "nota": nota}]},
            headers=coord,
        )
        assert r.status_code == 422, (nota, r.text)

    # Progreso de un legajo inexistente
    r = await cliente.get(
        "/seminarios/progreso?legajo_id=00000000-0000-0000-0000-000000000000", headers=coord
    )
    assert r.status_code == 404


async def test_solo_un_estudiante_activo_cursa_y_solo_seminarios_de_su_carrera(cliente, cabeceras, oferta, inscribir):
    coord = cabeceras["COORDINADOR"]
    seminario = await _crear_seminario(cliente, cabeceras, oferta["carreras"][0])
    url = f"/seminarios/{seminario['id']}/estudiantes"

    # PENDIENTE: todavía es aspirante
    _t, pendiente = await inscribir(dni="30000001")
    r = await cliente.post(url, json={"legajo_id": pendiente}, headers=coord)
    assert r.status_code == 422, r.text
    assert "ACTIVO" in r.json()["detail"]

    # ACTIVO, pero de otra carrera (carrera 1)
    _t, de_otra_carrera = await inscribir(dni="30000002", carrera=1, activo=True)
    r = await cliente.post(url, json={"legajo_id": de_otra_carrera}, headers=coord)
    assert r.status_code == 422, r.text
    assert "otra carrera" in r.json()["detail"]

    # ACTIVO y de la misma carrera: se inscribe
    _t, activo = await inscribir(dni="30000003", activo=True)
    assert (await cliente.post(url, json={"legajo_id": activo}, headers=coord)).status_code == 201


async def test_email_del_docente_se_valida_y_se_guarda_en_minusculas(cliente, cabeceras, oferta):
    datos = {"carrera_id": oferta["carreras"][0], "nombre": "Ética", "codigo": "ETI-09", "horas_catedra": 16}
    r = await cliente.post(
        "/seminarios/", json={**datos, "docente_email": "no-es-un-email"}, headers=cabeceras["COORDINADOR"]
    )
    assert r.status_code == 422

    r = await cliente.post(
        "/seminarios/", json={**datos, "docente_email": "  Docente@Fenix.TEST "}, headers=cabeceras["COORDINADOR"]
    )
    assert r.status_code == 201, r.text
    assert r.json()["docente_email"] == "docente@fenix.test"
    # Y el docente lo ve en su portal
    codigos = [s["codigo"] for s in (await cliente.get("/seminarios/", headers=cabeceras["DOCENTE"])).json()]
    assert "ETI-09" in codigos


async def test_cargar_nota_recalcula_semaforo_y_uuid_invalido_da_404(cliente, cabeceras, oferta, inscribir):
    from sqlalchemy import text
    from src.shared.database.connection import engine

    seminario = await _crear_seminario(cliente, cabeceras, oferta["carreras"][0], codigo="SEM-ACT")
    token, legajo_id = await inscribir(activo=True)
    await cliente.post(
        f"/seminarios/{seminario['id']}/estudiantes",
        json={"legajo_id": legajo_id}, headers=cabeceras["COORDINADOR"],
    )
    async with engine.begin() as conexion:
        await conexion.execute(
            text("UPDATE legajos SET fecha_activacion = now() - interval '900 days' WHERE id = :id"),
            {"id": legajo_id},
        )
    r = await cliente.get(f"/legajos/{legajo_id}/semaforo", headers=cabeceras["COORDINADOR"])
    assert r.status_code == 200 and r.json()["semaforo"] == "ROJO"

    # Al aprobar el único seminario obligatorio, el semáforo almacenado pasa a AMARILLO/VERDE sin esperar al job
    r = await cliente.patch(
        f"/seminarios/{seminario['id']}/notas",
        json={"notas": [{"legajo_id": legajo_id, "nota": 8}]},
        headers=cabeceras["DOCENTE"],
    )
    assert r.status_code == 200, r.text
    avance = (await cliente.get(f"/inscripciones/{token}/avance")).json()
    assert avance["semaforo"] != "ROJO"

    # Un legajo_id con formato inválido no debe dar 500
    r = await cliente.patch(
        f"/seminarios/{seminario['id']}/notas",
        json={"notas": [{"legajo_id": "no-es-uuid", "nota": 8}]},
        headers=cabeceras["DOCENTE"],
    )
    assert r.status_code == 404