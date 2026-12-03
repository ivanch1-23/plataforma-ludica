"""Páginas HTML de la aplicación."""

from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Form, HTTPException, Request, status
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from app import proyecto
from app.modelos import Docente, Nino
from app.rutas.dependencias import SesionDep
from app.servicios import actividades as servicio_actividades
from app.servicios import docentes as servicio_docentes
from app.servicios import mecanica as servicio_mecanica
from app.servicios import ninos as servicio_ninos
from app.servicios import reporte as servicio_reporte

CARPETA_APP = Path(__file__).resolve().parent.parent
plantillas = Jinja2Templates(directory=CARPETA_APP / "templates")

router = APIRouter(include_in_schema=False)


@router.get("/", response_class=HTMLResponse)
def inicio(request: Request):
    return plantillas.TemplateResponse(
        request,
        "inicio.html",
        {
            "aprendiz": proyecto.APRENDIZ,
            "curso": proyecto.CURSO,
            "mecanica": proyecto.MECANICA,
            "version": proyecto.VERSION,
        },
    )


@router.get("/entrar", response_class=HTMLResponse)
def pagina_entrar(request: Request):
    return plantillas.TemplateResponse(request, "entrar.html", {"error": None})


@router.post("/entrar")
def enviar_codigo_clase(codigo: Annotated[str, Form()]):
    codigo_limpio = codigo.strip().upper()
    return RedirectResponse(
        url=f"/entrar/{codigo_limpio}", status_code=status.HTTP_303_SEE_OTHER
    )


@router.get("/entrar/{codigo}", response_class=HTMLResponse)
def pagina_elegir(codigo: str, request: Request, sesion: SesionDep):
    clase = servicio_ninos.obtener_clase_por_codigo(sesion, codigo)
    if clase is None:
        return plantillas.TemplateResponse(
            request,
            "entrar.html",
            {"error": f"No encontramos ninguna clase con el código {codigo.upper()}."},
        )
    ninos = servicio_ninos.listar_ninos_por_clase(sesion, codigo) or []
    return plantillas.TemplateResponse(
        request,
        "elegir.html",
        {
            "clase": clase,
            "ninos": ninos,
            "avatares": servicio_ninos.AVATARES_PERMITIDOS,
            "error": None,
        },
    )


@router.post("/entrar/{codigo}")
def enviar_elegir(
    codigo: str,
    request: Request,
    sesion: SesionDep,
    nino_id: Annotated[int, Form()],
    avatar: Annotated[str, Form()],
):
    if avatar not in servicio_ninos.AVATARES_PERMITIDOS:
        clase = servicio_ninos.obtener_clase_por_codigo(sesion, codigo)
        if clase is None:
            return plantillas.TemplateResponse(
                request,
                "entrar.html",
                {"error": "Código de clase no válido."},
            )
        ninos = servicio_ninos.listar_ninos_por_clase(sesion, codigo) or []
        return plantillas.TemplateResponse(
            request,
            "elegir.html",
            {
                "clase": clase,
                "ninos": ninos,
                "avatares": servicio_ninos.AVATARES_PERMITIDOS,
                "error": "Elige un avatar válido.",
            },
        )
    nino = servicio_ninos.ingresar_nino(sesion, codigo, nino_id, avatar)
    if nino is None:
        return plantillas.TemplateResponse(
            request,
            "entrar.html",
            {"error": "Código de clase o niño no válido."},
        )
    request.session["nino_id"] = nino.id
    return RedirectResponse(url="/juego", status_code=status.HTTP_303_SEE_OTHER)


def _nino_en_sesion(request: Request, sesion: SesionDep) -> Nino | None:
    nino_id = request.session.get("nino_id")
    if nino_id is None:
        return None
    nino = sesion.get(Nino, nino_id)
    if nino is None:
        request.session.pop("nino_id", None)
    return nino


@router.get("/juego", response_class=HTMLResponse)
def pagina_juego(request: Request, sesion: SesionDep):
    nino = _nino_en_sesion(request, sesion)
    if nino is None:
        return RedirectResponse(url="/entrar", status_code=status.HTTP_303_SEE_OTHER)
    actividades = servicio_actividades.listar_actividades(sesion)
    progreso = servicio_mecanica.progreso(sesion, nino.id)
    return plantillas.TemplateResponse(
        request,
        "juego.html",
        {"nino": nino, "actividades": actividades, "progreso": progreso},
    )


@router.get("/juego/{actividad_id}", response_class=HTMLResponse)
def pagina_jugar_actividad(actividad_id: int, request: Request, sesion: SesionDep):
    nino = _nino_en_sesion(request, sesion)
    if nino is None:
        return RedirectResponse(url="/entrar", status_code=status.HTTP_303_SEE_OTHER)
    actividad = servicio_actividades.obtener_actividad(sesion, actividad_id)
    if actividad is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Actividad no encontrada.",
        )
    return plantillas.TemplateResponse(
        request,
        "jugar.html",
        {"nino": nino, "actividad": actividad},
    )


@router.post("/salir")
def salir_nino(request: Request):
    request.session.pop("nino_id", None)
    return RedirectResponse(url="/entrar", status_code=status.HTTP_303_SEE_OTHER)


@router.get("/docente/ingreso", response_class=HTMLResponse)
def pagina_docente_ingreso(request: Request):
    return plantillas.TemplateResponse(request, "docente_ingreso.html", {"error": None})


@router.post("/docente/ingreso")
def enviar_docente_ingreso(
    request: Request,
    sesion: SesionDep,
    usuario: Annotated[str, Form()],
    contrasena: Annotated[str, Form()],
):
    docente = servicio_docentes.autenticar(sesion, usuario.strip(), contrasena)
    if docente is None:
        return plantillas.TemplateResponse(
            request,
            "docente_ingreso.html",
            {"error": "Usuario o contraseña incorrectos."},
        )
    request.session["docente_id"] = docente.id
    return RedirectResponse(
        url="/docente/reporte", status_code=status.HTTP_303_SEE_OTHER
    )


def _docente_en_sesion(request: Request, sesion: SesionDep) -> Docente | None:
    docente_id = request.session.get("docente_id")
    if docente_id is None:
        return None
    docente = sesion.get(Docente, docente_id)
    if docente is None:
        request.session.pop("docente_id", None)
    return docente


@router.get("/docente/reporte", response_class=HTMLResponse)
def pagina_docente_reporte(
    request: Request, sesion: SesionDep, alias: str | None = None
):
    docente = _docente_en_sesion(request, sesion)
    if docente is None:
        return RedirectResponse(
            url="/docente/ingreso", status_code=status.HTTP_303_SEE_OTHER
        )
    filas = servicio_reporte.generar_reporte(sesion, alias)
    return plantillas.TemplateResponse(
        request,
        "reporte.html",
        {"filas": filas, "alias_filtro": alias or "", "docente": docente},
    )


@router.post("/docente/salir")
def salir_docente_web(request: Request):
    request.session.pop("docente_id", None)
    return RedirectResponse(
        url="/docente/ingreso", status_code=status.HTTP_303_SEE_OTHER
    )


@router.get("/sw.js")
def service_worker():
    """El service worker se sirve desde la raíz para controlar todo el sitio."""
    return FileResponse(
        CARPETA_APP / "static" / "sw.js",
        media_type="application/javascript",
        headers={"Cache-Control": "no-cache"},
    )
