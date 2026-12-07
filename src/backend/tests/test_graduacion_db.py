import pytest
from fastapi import HTTPException
from sqlalchemy import func, select
from datetime import datetime, timezone
from src.conduccion import servicio
from src.conduccion.esquemas import AccionLegajoPeticion
from src.conduccion.modelos import AuditoriaConduccionORM, GestionLegajoORM, NotificacionConduccionORM
from src.usuarios.modelos import RolORM
from test_seminarios_db import crear_escenario_seminario


@pytest.mark.parametrize("estado", ["ACTIVO", "EN_RIESGO"])
async def test_graduacion_persiste_auditoria_correo_y_rechaza_repeticion(base_cierre, estado):
    _, sesiones = base_cierre
    async with sesiones() as db:
        escenario = await crear_escenario_seminario(db)
        legajo = escenario["legajo"]
        legajo.estado = estado
        db.add(GestionLegajoORM(legajo_id=legajo.id, numero_legajo="26-001-001",
            fecha_matricula=datetime.now(timezone.utc)))
        rol = RolORM(nombre="COORDINADOR")
        db.add(rol)
        actor = escenario["docente"]
        actor.rol = rol
        await db.commit()
        datos = AccionLegajoPeticion(accion="GRADUAR", estado_esperado=estado,
            comentario="  Resolución académica 12/2026  ")
        resultado = await servicio.ejecutar_transaccion(db,
            lambda: servicio.aplicar_accion(db, legajo.id, datos, actor))
        assert resultado["estado"] == "GRADUADO"
        await db.refresh(legajo)
        assert legajo.estado == "GRADUADO"
        evento = await db.scalar(select(AuditoriaConduccionORM).where(
            AuditoriaConduccionORM.accion == "GRADUAR"))
        assert evento.actor_id == actor.id
        assert evento.fecha is not None
        assert evento.anterior == {"estado": estado}
        assert evento.nuevo["estado"] == "GRADUADO"
        assert evento.comentario == "Resolución académica 12/2026"
        correo = await db.scalar(select(NotificacionConduccionORM))
        assert correo.destinatario == legajo.correo_electronico
        assert "graduación" in correo.contenido
        with pytest.raises(HTTPException) as error:
            await servicio.aplicar_accion(db, legajo.id, datos, actor)
        assert error.value.status_code == 409
        assert await db.scalar(select(func.count()).select_from(NotificacionConduccionORM)) == 1

