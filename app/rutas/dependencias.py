"""Dependencias compartidas de FastAPI para sesión de base de datos y usuarios."""

from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from sqlmodel import Session

from app.db import obtener_sesion
from app.modelos import Docente, Nino

SesionDep = Annotated[Session, Depends(obtener_sesion)]


def nino_actual(request: Request, sesion: SesionDep) -> Nino:
    """Obtiene el niño autenticado en la sesión o responde 401."""
    nino_id = request.session.get("nino_id")
    if nino_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Debes ingresar con tu clase y alias primero.",
        )
    nino = sesion.get(Nino, nino_id)
    if nino is None:
        request.session.pop("nino_id", None)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Sesión de niño no válida.",
        )
    return nino


NinoActualDep = Annotated[Nino, Depends(nino_actual)]


def docente_actual(request: Request, sesion: SesionDep) -> Docente:
    """Obtiene el docente autenticado en la sesión o responde 401."""
    docente_id = request.session.get("docente_id")
    if docente_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Debes iniciar sesión como docente.",
        )
    docente = sesion.get(Docente, docente_id)
    if docente is None:
        request.session.pop("docente_id", None)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Sesión de docente no válida.",
        )
    return docente


DocenteActualDep = Annotated[Docente, Depends(docente_actual)]
