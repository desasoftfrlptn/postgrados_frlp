"""Controller HTTP del recurso Legajos."""

from io import BytesIO
import os
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from fastapi.responses import Response, StreamingResponse
from starlette.concurrency import run_in_threadpool
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.shared.database.session import get_db
from src.inscripcion.infrastructure.pdf_legajo import generar_pdf_legajo
from src.inscripcion.infrastructure.orm_models import Cohorte
from src.gestion_documental.application.services import listar_documentos
from src.gestion_documental.presentation.schemas import DocumentoResponse
from src.seguimiento_graduacion.infrastructure.orm_models import TrabajoFinal
from src.seguimiento_graduacion.presentation.schemas import TrabajoFinalResponse
from openpyxl import Workbook

from src.inscripcion.application.service import LegajoService
from src.inscripcion.domain.exceptions import (
    AccesoDenegado,
    CohorteNoEncontrada,
    ConflictoLegajo,
    InscripcionCerrada,
    LegajoNoEncontrado,
    ReglaNegocioInvalida,
    TransicionNoPermitida,
)
from src.inscripcion.presentation.dependencies import get_legajo_service
from src.inscripcion.presentation.schemas import (
    CambioEstadoRequest,
    CrearLegajoRequest,
    LegajoPagina,
    LegajoResponse,
    LegajoCPRPagina,
    LegajoCPRResponse,
)
from src.shared.auth.orm_models import Usuario
from src.shared.auth.dependencies import get_current_user, require_role
from src.acceso.controllers.dependencies import require_tipo_enlace
from src.acceso.controllers.dependencies import get_acceso_service
from src.acceso.services.service import AccesoService, AccesoError

router = APIRouter(prefix="/legajos", tags=["Legajos"])


def _http_error(error: Exception) -> HTTPException:
    if isinstance(error, AccesoError):
        return HTTPException(status_code=429, detail=str(error))
    if isinstance(error, LegajoNoEncontrado):
        return HTTPException(status_code=404, detail=str(error))
    if isinstance(error, CohorteNoEncontrada):
        return HTTPException(status_code=404, detail=str(error))
    if isinstance(error, InscripcionCerrada):
        return HTTPException(status_code=409, detail=str(error))
    if isinstance(error, ConflictoLegajo):
        return HTTPException(status_code=409, detail={
            "error": "CONFLICT", "message": error.message, "field": error.field
        })
    if isinstance(error, AccesoDenegado):
        return HTTPException(status_code=403, detail=str(error))
    if isinstance(error, TransicionNoPermitida):
        return HTTPException(status_code=409, detail=str(error))
    if isinstance(error, ReglaNegocioInvalida):
        return HTTPException(status_code=422, detail=str(error))
    return HTTPException(status_code=500, detail="Error interno del módulo de legajos")


@router.post("", response_model=LegajoResponse, status_code=status.HTTP_201_CREATED)
async def crear(
    datos: CrearLegajoRequest,
    request: Request,
    service: LegajoService = Depends(get_legajo_service),
    acceso=Depends(require_tipo_enlace("INSCRIPCION")),
    acceso_service: AccesoService = Depends(get_acceso_service),
):
    try:
        await acceso_service.verificar_limite(request.client.host if request and request.client else "unknown", "crear_legajo")
        return await service.crear_legajo(datos.model_dump(), cohorte_autorizada=acceso["cohorte_id"])
    except (CohorteNoEncontrada, InscripcionCerrada, ConflictoLegajo, AccesoDenegado, AccesoError) as error:
        raise _http_error(error) from error


@router.get("/exportar")
async def exportar(
    estado: str | None = None,
    cohorte_id: UUID | None = None,
    tipo_carrera: str | None = None,
    solicita_beca: bool | None = None,
    dni: str | None = None,
    apellido: str | None = None,
    service: LegajoService = Depends(get_legajo_service),
    _: Usuario = Depends(require_role("coordinador")),
):
    filtros = {
        "estado": estado, "cohorte_id": cohorte_id,
        "tipo_carrera": tipo_carrera, "solicita_beca": solicita_beca,
        "dni": dni, "apellido": apellido,
    }
    resultado = await service.listar_legajos(page=1, limit=500, filtros=filtros)
    wb = Workbook()
    ws = wb.active
    ws.title = "Legajos"
    ws.append(["N° Legajo", "Apellido", "Nombre", "DNI", "Email", "Estado", "Cohorte", "Carrera", "Solicita beca"])
    for item in resultado["data"]:
        ws.append([
            item.numero_legajo, item.apellido, item.nombre, item.dni,
            item.email, item.estado, str(item.cohorte_id), item.carrera_elegida,
            "Sí" if item.solicita_beca else "No",
        ])
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    for columna in ws.columns:
        letra = columna[0].column_letter
        ws.column_dimensions[letra].width = min(
            max(max(len(str(celda.value or "")) for celda in columna) + 2, 12), 35
        )
    archivo = BytesIO()
    wb.save(archivo)
    archivo.seek(0)
    return StreamingResponse(
        archivo,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": 'attachment; filename="legajos.xlsx"'},
    )


@router.get("", response_model=LegajoCPRPagina | LegajoPagina)
async def listar(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    estado: str | None = None,
    cohorte_id: UUID | None = None,
    tipo_carrera: str | None = None,
    solicita_beca: bool | None = None,
    dni: str | None = None,
    apellido: str | None = Query(None, min_length=3),
    service: LegajoService = Depends(get_legajo_service),
    usuario: Usuario = Depends(require_role("coordinador", "cpr")),
):
    if usuario.rol == "cpr" and (dni is not None or solicita_beca is not None):
        raise HTTPException(status_code=403, detail="Filtro no autorizado")
    filtros = {
        "estado": estado, "cohorte_id": cohorte_id,
        "tipo_carrera": tipo_carrera, "solicita_beca": solicita_beca,
        "dni": dni, "apellido": apellido,
    }
    resultado = await service.listar_legajos(page=page, limit=limit, filtros=filtros)
    if usuario.rol == "cpr":
        return LegajoCPRPagina.model_validate(resultado)
    return LegajoPagina.model_validate(resultado)


@router.get("/{legajo_id}", response_model=LegajoCPRResponse | LegajoResponse)
async def detalle(
    legajo_id: UUID,
    service: LegajoService = Depends(get_legajo_service),
    usuario: Usuario = Depends(get_current_user),
):
    try:
        legajo = await service.obtener_legajo(
            legajo_id, usuario_email=usuario.email, usuario_rol=usuario.rol,
            usuario_id=usuario.id, permitir_cpr=True,
        )
        if usuario.rol == "cpr":
            return LegajoCPRResponse.model_validate(legajo)
        return LegajoResponse.model_validate(legajo)
    except (LegajoNoEncontrado, AccesoDenegado) as error:
        raise _http_error(error) from error


@router.patch("/{legajo_id}/estado")
async def actualizar_estado(
    legajo_id: UUID,
    datos: CambioEstadoRequest,
    service: LegajoService = Depends(get_legajo_service),
    usuario: Usuario = Depends(get_current_user),
):
    try:
        legajo, token_activacion = await service.cambiar_estado(
            legajo_id,
            nuevo_estado=datos.estado,
            comentario=datos.comentario,
            usuario_email=usuario.email,
            usuario_rol=usuario.rol,
        )
        resultado = LegajoResponse.model_validate(legajo).model_dump(mode="json")
        """IMPORTANTE: falta implementar en el frontend la activación de una cuenta"""
        """Falta también en un futuro enviar un correo con la url para activar la cuenta"""
        if token_activacion:
            resultado["url_activacion"] = f"{os.getenv('FRONTEND_URL', 'http://localhost:5173').rstrip('/')}/activar-cuenta?token={token_activacion}"
        return resultado
    except (
        LegajoNoEncontrado, AccesoDenegado, TransicionNoPermitida,
        ReglaNegocioInvalida, ConflictoLegajo,
    ) as error:
        raise _http_error(error) from error


@router.get("/{legajo_id}/exportar-pdf", response_class=Response)
async def exportar_pdf(
    legajo_id: UUID,
    service: LegajoService = Depends(get_legajo_service),
    usuario: Usuario = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        legajo = await service.obtener_legajo(legajo_id, usuario_email=usuario.email,
            usuario_rol=usuario.rol, usuario_id=usuario.id)
    except (LegajoNoEncontrado, AccesoDenegado) as error:
        raise _http_error(error) from error
    cohorte = await db.get(Cohorte, legajo.cohorte_id)
    documentos = await listar_documentos(db, legajo_id)
    trabajo = await db.scalar(select(TrabajoFinal).where(TrabajoFinal.legajo_id == legajo_id))
    contenido = await run_in_threadpool(generar_pdf_legajo,
        LegajoResponse.model_validate(legajo).model_dump(), cohorte.nombre if cohorte else "No disponible",
        [DocumentoResponse.model_validate(d).model_dump() for d in documentos],
        TrabajoFinalResponse.model_validate(trabajo).model_dump() if trabajo else None)
    return Response(contenido, media_type="application/pdf", headers={
        "Content-Disposition": f'attachment; filename="legajo-{legajo_id}.pdf"',
        "Cache-Control": "no-store",
    })
