import json
import re
from datetime import datetime, timedelta, timezone
from urllib.parse import unquote
from uuid import uuid4
import pytest
from fastapi import HTTPException, Response
from jose import jwt
from sqlalchemy import select
from src.conduccion.modelos import AuditoriaConduccionORM, GestionLegajoORM, NotificacionConduccionORM
from src.inscripcion.presentacion import rutas
from test_seminarios_db import crear_escenario_seminario


async def test_observado_se_corrige_y_token_no_se_reutiliza(base_cierre, monkeypatch):
    _, sesiones = base_cierre
    monkeypatch.setenv("FRONTEND_URL", "http://localhost:3000")
    async with sesiones() as db:
        escenario = await crear_escenario_seminario(db)
        legajo = escenario["legajo"]
        legajo.estado = "OBSERVADO"
        legajo.numero_seguimiento = legajo.numero_seguimiento.upper()
        legajo.dni_pasaporte = "35123456"
        gestion = GestionLegajoORM(legajo_id=legajo.id, observaciones="Corregí el domicilio",
            documentacion_a_corregir=[], datos_verificados=True)
        db.add(gestion)
        await db.commit()
        seguimiento = legajo.numero_seguimiento
        await rutas.solicitar_correccion(rutas.SolicitarCorreccion(
            numero_seguimiento=seguimiento, dni_pasaporte=legajo.dni_pasaporte), db)
        correo = await db.scalar(select(NotificacionConduccionORM))
        token = unquote(re.search(r"correccion=([^\s]+)", correo.contenido).group(1))
        response = Response()
        recuperado = await rutas.recuperar_correccion(rutas.TokenCorreccion(token=token), response, db)
        assert response.headers["Cache-Control"] == "no-store"
        cambios = recuperado["datos"]
        cambios["domicilio"] = "Calle 60 número 500"
        resultado = await rutas.reenviar_correccion(token=token, datos=json.dumps(cambios),
            tipos=[], archivos=[], db=db)
        assert resultado.estado == "PENDIENTE"
        assert resultado.numero_seguimiento == seguimiento
        await db.refresh(gestion)
        assert gestion.observaciones is None
        assert gestion.datos_verificados is False
        assert gestion.documentacion_a_corregir == []
        evento = await db.scalar(select(AuditoriaConduccionORM).where(
            AuditoriaConduccionORM.accion == "REENVIAR_INSCRIPCION"))
        assert evento.anterior == {"estado": "OBSERVADO"}
        assert evento.nuevo == {"estado": "PENDIENTE"}
        with pytest.raises(HTTPException) as error:
            await rutas.obtener_inscripcion_correccion(db, token)
        assert error.value.status_code == 409
        # Ni siquiera reabrir otra observación habilita el enlace ya consumido.
        legajo.estado = "OBSERVADO"
        await db.commit()
        with pytest.raises(HTTPException) as error:
            await rutas.obtener_inscripcion_correccion(db, token)
        assert error.value.status_code == 409



@pytest.mark.parametrize("payload", [
    {"exp": datetime.now(timezone.utc) - timedelta(hours=1), "finalidad": "corregir_inscripcion"},
    {"exp": datetime.now(timezone.utc) + timedelta(hours=1), "finalidad": "sesion"},
])
async def test_correccion_rechaza_token_vencido_o_de_otro_uso(payload, db):
    token = jwt.encode({**payload, "sub": str(uuid4()), "solicitud": str(uuid4())},
        rutas.SECRET_KEY, algorithm=rutas.ALGORITHM)
    with pytest.raises(HTTPException) as error:
        await rutas.obtener_inscripcion_correccion(db, token)
    assert error.value.status_code == 400
    db.scalar.assert_not_awaited()

