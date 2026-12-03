"""Rutas de la API para la entrada y sesión de los niños."""

from fastapi import APIRouter, HTTPException, Request, status

from app.esquemas import IngresoEntrada, NinoSalida
from app.rutas.dependencias import NinoActualDep, SesionDep
from app.servicios import ninos as servicio_ninos

router = APIRouter(prefix="/api", tags=["Niños"])


@router.get("/clases/{codigo}/ninos", response_model=list[NinoSalida])
def listar_ninos_clase(codigo: str, sesion: SesionDep):
    """Lista los niños registrados en la clase indicada por su código."""
    ninos = servicio_ninos.listar_ninos_por_clase(sesion, codigo)
    if ninos is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Clase no encontrada.",
        )
    return ninos


@router.post("/ingreso", response_model=NinoSalida)
def ingresar(datos: IngresoEntrada, request: Request, sesion: SesionDep):
    """Guarda el avatar elegido por el niño y abre su sesión."""
    nino = servicio_ninos.ingresar_nino(
        sesion, datos.codigo, datos.nino_id, datos.avatar
    )
    if nino is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Clase o niño no encontrado.",
        )
    request.session["nino_id"] = nino.id
    return nino


@router.get("/yo", response_model=NinoSalida)
def yo(nino: NinoActualDep):
    """Devuelve los datos del niño autenticado en la sesión."""
    return nino


@router.post("/salida", status_code=status.HTTP_204_NO_CONTENT)
def salida(request: Request):
    """Cierra la sesión del niño."""
    request.session.pop("nino_id", None)
