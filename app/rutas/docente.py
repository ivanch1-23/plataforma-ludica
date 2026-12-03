"""Rutas de la API para la sesión del docente."""

from fastapi import APIRouter, HTTPException, Request, status

from app.esquemas import DocenteIngresoEntrada, DocenteSalida
from app.rutas.dependencias import DocenteActualDep, SesionDep
from app.servicios import docentes as servicio_docentes
from app.servicios import reporte as servicio_reporte

router = APIRouter(prefix="/api", tags=["Docente"])


@router.post("/docente/ingreso", response_model=DocenteSalida)
def ingresar_docente(
    datos: DocenteIngresoEntrada, request: Request, sesion: SesionDep
):
    """Autentica al docente y abre su sesión."""
    docente = servicio_docentes.autenticar(sesion, datos.usuario, datos.contrasena)
    if docente is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o contraseña incorrectos.",
        )
    request.session["docente_id"] = docente.id
    return docente


@router.post("/docente/salida", status_code=status.HTTP_204_NO_CONTENT)
def salir_docente(request: Request):
    """Cierra la sesión del docente."""
    request.session.pop("docente_id", None)


@router.get("/reporte")
def obtener_reporte(
    docente: DocenteActualDep,
    sesion: SesionDep,
    alias: str | None = None,
):
    """Devuelve el reporte de progreso por niño filtrado opcionalmente por alias."""
    _ = docente
    return servicio_reporte.generar_reporte(sesion, alias)
