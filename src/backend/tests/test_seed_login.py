import re
from types import SimpleNamespace
import pytest
from sqlalchemy import func, select
from src.conduccion.modelos import NotificacionConduccionORM
from src.scripts import cargar_demo
from src.usuarios.esquemas import LoginPeticion
from src.usuarios.modelos import UsuarioORM
from src.usuarios.servicio import iniciar_sesion


async def test_seed_login_todos_los_roles_repetible_sin_cambiar_claves(base_cierre, monkeypatch, capsys):
    engine, sesiones = base_cierre
    monkeypatch.setenv("ENVIRONMENT", "development")
    monkeypatch.setattr(cargar_demo, "engine", engine)
    monkeypatch.setattr(cargar_demo, "AsyncSessionLocal", sesiones)
    await cargar_demo.cargar()
    salida = capsys.readouterr().out
    clave = re.search(r"NUEVAS cuentas demo: (\S+)", salida).group(1)
    async with sesiones() as db:
        usuarios = list(await db.scalars(select(UsuarioORM)))
        hashes = {u.id: u.contrasena_hash for u in usuarios}
        roles = set()
        for usuario in usuarios:
            datos = LoginPeticion(correo_electronico=usuario.correo_electronico, contrasena=clave)
            autenticado, token = await iniciar_sesion(datos.correo_electronico, datos.contrasena, db)
            assert token
            roles.add(autenticado.rol.nombre)
        assert roles == {"ADMIN", "COORDINADOR", "CPR", "DOCENTE", "ALUMNO"}
        assert await db.scalar(select(func.count()).select_from(NotificacionConduccionORM)) == 0
    await cargar_demo.cargar()
    assert "No se crearon nuevas cuentas" in capsys.readouterr().out
    async with sesiones() as db:
        assert {u.id: u.contrasena_hash for u in await db.scalars(select(UsuarioORM))} == hashes



def test_reparacion_seed_conserva_correo_personal_y_hash():
    usuario = SimpleNamespace(correo_electronico="admin@demo.example.invalid", contrasena_hash="hash-existente")
    cargar_demo.reparar_correo_demo(usuario, "admin")
    assert usuario.correo_electronico == "admin@demo.example.com"
    assert usuario.contrasena_hash == "hash-existente"
    usuario.correo_electronico = "personal@example.com"
    cargar_demo.reparar_correo_demo(usuario, "admin")
    assert usuario.correo_electronico == "personal@example.com"



async def test_seed_no_permitido_fuera_de_desarrollo(monkeypatch):
    monkeypatch.setenv("ENVIRONMENT", "production")
    with pytest.raises(SystemExit, match="development"):
        await cargar_demo.cargar()

