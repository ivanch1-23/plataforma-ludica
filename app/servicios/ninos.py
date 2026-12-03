"""Servicios de negocio para el ingreso y consulta de niños."""

from sqlmodel import Session, select

from app.modelos import Clase, Nino

AVATARES_PERMITIDOS = ("colibri", "tortuga", "delfin", "jaguar", "buho", "rana")


def obtener_clase_por_codigo(sesion: Session, codigo: str) -> Clase | None:
    """Busca una clase por su código en mayúsculas."""
    codigo_normalizado = codigo.strip().upper()
    return sesion.exec(select(Clase).where(Clase.codigo == codigo_normalizado)).first()


def listar_ninos_por_clase(sesion: Session, codigo: str) -> list[Nino] | None:
    """Devuelve los niños de una clase ordenados por id, o None si la clase no existe."""
    clase = obtener_clase_por_codigo(sesion, codigo)
    if clase is None:
        return None
    return list(
        sesion.exec(
            select(Nino).where(Nino.clase_id == clase.id).order_by(Nino.id)
        ).all()
    )


def ingresar_nino(
    sesion: Session, codigo: str, nino_id: int, avatar: str
) -> Nino | None:
    """Valida que el niño pertenezca a la clase, guarda su avatar y lo devuelve."""
    clase = obtener_clase_por_codigo(sesion, codigo)
    if clase is None:
        return None
    nino = sesion.exec(
        select(Nino).where(Nino.id == nino_id, Nino.clase_id == clase.id)
    ).first()
    if nino is None:
        return None
    nino.avatar = avatar
    sesion.add(nino)
    sesion.commit()
    sesion.refresh(nino)
    return nino
