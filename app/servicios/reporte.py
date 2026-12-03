"""Servicios de negocio para el reporte de progreso del docente."""

from sqlmodel import Session, select

from app.modelos import Intento, Nino


def generar_reporte(sesion: Session, alias: str | None = None) -> list[dict]:
    """Construye una fila de progreso por cada niño, ordenada por alias."""
    ninos = sesion.exec(select(Nino).order_by(Nino.alias)).all()
    filtro = alias.strip().lower() if alias else ""
    if filtro:
        ninos = [nino for nino in ninos if filtro in nino.alias.lower()]

    filas: list[dict] = []
    for nino in ninos:
        intentos = sesion.exec(
            select(Intento).where(Intento.nino_id == nino.id)
        ).all()
        filas.append(
            {
                "nino_id": nino.id,
                "alias": nino.alias,
                "avatar": nino.avatar,
                "intentos": len(intentos),
                "actividades_completadas": len(
                    {intento.actividad_id for intento in intentos}
                ),
                "tiempo_juego_segundos": sum(
                    intento.duracion_segundos for intento in intentos
                ),
            }
        )
    return filas
