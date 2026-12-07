import pytest

from src.inscripcion.presentacion.rutas import estadisticas_administrativas
from src.seminarios.aplicacion.servicio import listar_alumnos_seminario
from src.usuarios.servicio import crear_token
from fastapi import HTTPException
from test_seminarios_db import crear_escenario_seminario


@pytest.mark.parametrize("rol", ["COORDINADOR", "DOCENTE", "ALUMNO", "CPR"])
def test_datos_exportacion_administrativa_exigen_admin(cliente, db, usuario, rol):
    usuario.rol.nombre = rol
    db.scalar.return_value = usuario
    token = crear_token(usuario.id, rol)
    respuesta = cliente.get("/api/v1/inscripcion/estadisticas-administrativas",
        headers={"Authorization": f"Bearer {token}"})
    assert respuesta.status_code == 403
    db.execute.assert_not_awaited()


async def test_reporte_filtra_carrera_y_cuenta_graduados(base_cierre):
    _, sesiones = base_cierre
    async with sesiones() as db:
        elegido = await crear_escenario_seminario(db)
        await crear_escenario_seminario(db)
        elegido["legajo"].estado = "GRADUADO"
        await db.commit()
        reporte = await estadisticas_administrativas(carrera_id=elegido["carrera"].id, db=db)
        assert reporte["estudiantes"] == {"GRADUADO": 1}
        assert reporte["carreras"]["Activas"] == 1
        assert reporte["seminarios"]["Activos"] == 1
        assert reporte["cohortes"]["Abiertas"] == 1
        assert all(isinstance(valor, int) for grupo in reporte.values() for valor in grupo.values())


async def test_exportacion_docente_no_lee_alumnos_de_otro_seminario(base_cierre):
    _, sesiones = base_cierre
    async with sesiones() as db:
        escenario = await crear_escenario_seminario(db)
        with pytest.raises(HTTPException) as error:
            await listar_alumnos_seminario(escenario["seminario"].id,
                escenario["otro_docente"].id, db)
        assert error.value.status_code == 403
