"""Rutas de la API para jugar actividades y registrar intentos."""

from fastapi import APIRouter, HTTPException, status

from app.esquemas import (
    ActividadJugarSalida,
    IntentoEntrada,
    IntentoSalida,
    RespuestaEntrada,
    RespuestaSalida,
)
from app.rutas.dependencias import NinoActualDep, SesionDep
from app.servicios import juego as servicio_juego
from app.servicios import mecanica as servicio_mecanica

router = APIRouter(prefix="/api", tags=["Juego"])


@router.get("/actividades/{actividad_id}/jugar", response_model=ActividadJugarSalida)
def jugar_actividad(actividad_id: int, nino: NinoActualDep, sesion: SesionDep):
    """Entrega la actividad con sus preguntas sin respuesta correcta."""
    _ = nino
    actividad = servicio_juego.obtener_actividad_para_jugar(sesion, actividad_id)
    if actividad is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Actividad no encontrada.",
        )
    return actividad


@router.post("/actividades/{actividad_id}/respuestas", response_model=RespuestaSalida)
def responder_pregunta(
    actividad_id: int,
    datos: RespuestaEntrada,
    nino: NinoActualDep,
    sesion: SesionDep,
):
    """Evalúa la respuesta del niño en el servidor."""
    _ = nino
    resultado = servicio_juego.verificar_respuesta(
        sesion, actividad_id, datos.pregunta_id, datos.respuesta
    )
    if resultado is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pregunta no encontrada en esta actividad.",
        )
    return resultado


@router.post(
    "/intentos", response_model=IntentoSalida, status_code=status.HTTP_201_CREATED
)
def crear_intento(datos: IntentoEntrada, nino: NinoActualDep, sesion: SesionDep):
    """Guarda el intento del niño autenticado."""
    intento = servicio_juego.registrar_intento(sesion, nino.id, datos)
    if intento is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Actividad no encontrada.",
        )
    servicio_mecanica.al_registrar_intento(sesion, nino.id)
    return intento


@router.get("/progreso")
def obtener_progreso(nino: NinoActualDep, sesion: SesionDep):
    """Devuelve el progreso de la mecánica para el niño de la sesión."""
    return servicio_mecanica.progreso(sesion, nino.id)
