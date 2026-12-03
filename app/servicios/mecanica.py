"""Regla de negocio de la mecánica Racha diaria."""

from datetime import date, timedelta

from sqlmodel import Session, select

from app.modelos import Intento
from app.servicios.fechas import hoy_colombia

PUNTOS_BASE = 10
PUNTOS_EXTRA_POR_DIA = 5
PUNTOS_MAXIMOS_DIA = 35


def puntos_del_dia(dia_de_racha: int) -> int:
    """Calcula los puntos otorgados según el día consecutivo de racha."""
    if dia_de_racha < 1:
        return 0
    return min(
        PUNTOS_BASE + PUNTOS_EXTRA_POR_DIA * (dia_de_racha - 1),
        PUNTOS_MAXIMOS_DIA,
    )


def estado_racha(sesion: Session, nino_id: int, hoy: date) -> dict[str, int]:
    """Calcula racha actual, racha más larga y puntos acumulados hasta hoy."""
    fechas = sesion.exec(
        select(Intento.fecha).where(Intento.nino_id == nino_id)
    ).all()
    dias = sorted({fecha.date() for fecha in fechas if fecha.date() <= hoy})
    if not dias:
        return {"racha_actual": 0, "racha_mas_larga": 0, "puntos": 0}

    racha = 0
    racha_mas_larga = 0
    puntos = 0
    dia_anterior: date | None = None

    for dia in dias:
        if dia_anterior is not None and (dia - dia_anterior).days == 1:
            racha += 1
        else:
            racha = 1
        racha_mas_larga = max(racha_mas_larga, racha)
        puntos += puntos_del_dia(racha)
        dia_anterior = dia

    ayer = hoy - timedelta(days=1)
    racha_actual = racha if dia_anterior in (hoy, ayer) else 0
    return {
        "racha_actual": racha_actual,
        "racha_mas_larga": racha_mas_larga,
        "puntos": puntos,
    }


def al_registrar_intento(sesion: Session, nino_id: int) -> None:
    """Gancho ejecutado al registrar un intento (sin estado adicional en Racha diaria)."""
    _ = (sesion, nino_id)


def progreso(sesion: Session, nino_id: int) -> dict[str, int]:
    """Devuelve el estado actual de la racha del niño en la fecha de Colombia."""
    return estado_racha(sesion, nino_id, hoy_colombia())
