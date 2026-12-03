"""Esquemas de Pydantic para validación y respuesta de la API de actividades."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

AvatarLiteral = Literal["colibri", "tortuga", "delfin", "jaguar", "buho", "rana"]


class NinoSalida(BaseModel):
    """Representación pública de un niño."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    alias: str
    avatar: str


class IngresoEntrada(BaseModel):
    """Datos de entrada para el ingreso de un niño a su clase."""

    codigo: str = Field(min_length=1)
    nino_id: int = Field(ge=1)
    avatar: AvatarLiteral


class PreguntaEntrada(BaseModel):
    """Datos de entrada para crear o reemplazar una pregunta."""

    enunciado: str = Field(min_length=1)
    opciones: list[str] = Field(min_length=3, max_length=4)
    respuesta_correcta: str

    @field_validator("enunciado")
    @classmethod
    def validar_enunciado_no_vacio(cls, valor: str) -> str:
        """Verifica que el enunciado no esté compuesto solo por espacios."""
        texto = valor.strip()
        if not texto:
            raise ValueError("El enunciado de la pregunta no puede estar vacío.")
        return texto

    @model_validator(mode="after")
    def validar_respuesta_en_opciones(self) -> "PreguntaEntrada":
        """Comprueba que la respuesta correcta pertenezca a la lista de opciones."""
        if self.respuesta_correcta not in self.opciones:
            raise ValueError("La respuesta correcta debe estar entre las opciones.")
        return self


class PreguntaSalida(BaseModel):
    """Representación de una pregunta devuelta por la API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    enunciado: str
    opciones: list[str]
    respuesta_correcta: str


class ActividadEntrada(BaseModel):
    """Datos de entrada para crear o actualizar una actividad con sus preguntas."""

    titulo: str = Field(min_length=1)
    descripcion: str = ""
    orden: int = Field(ge=1)
    preguntas: list[PreguntaEntrada] = Field(min_length=5)

    @field_validator("titulo")
    @classmethod
    def validar_titulo_no_vacio(cls, valor: str) -> str:
        """Verifica que el título no esté compuesto solo por espacios."""
        texto = valor.strip()
        if not texto:
            raise ValueError("El título de la actividad no puede estar vacío.")
        return texto


class ActividadSalida(BaseModel):
    """Representación de una actividad con sus preguntas devuelta por la API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    titulo: str
    descripcion: str
    orden: int
    preguntas: list[PreguntaSalida]


class PreguntaJugarSalida(BaseModel):
    """Pregunta entregada al jugador sin incluir la respuesta correcta."""

    id: int
    enunciado: str
    opciones: list[str]


class ActividadJugarSalida(BaseModel):
    """Actividad entregada para jugar sin respuestas correctas."""

    id: int
    titulo: str
    descripcion: str
    preguntas: list[PreguntaJugarSalida]


class RespuestaEntrada(BaseModel):
    """Respuesta enviada por el niño para una pregunta."""

    pregunta_id: int = Field(ge=1)
    respuesta: str = Field(min_length=1)


class RespuestaSalida(BaseModel):
    """Resultado de verificar una respuesta en el servidor."""

    correcta: bool
    respuesta_correcta: str


class IntentoEntrada(BaseModel):
    """Datos de entrada para registrar un intento completado."""

    actividad_id: int = Field(ge=1)
    aciertos: int = Field(ge=0)
    total: int = Field(ge=1)
    duracion_segundos: int = Field(ge=0)

    @model_validator(mode="after")
    def validar_aciertos_no_superan_total(self) -> "IntentoEntrada":
        """Comprueba que los aciertos no sean mayores que el total de preguntas."""
        if self.aciertos > self.total:
            raise ValueError("Los aciertos no pueden ser mayores que el total.")
        return self


class IntentoSalida(BaseModel):
    """Resumen del intento registrado."""

    id: int
    actividad_id: int
    aciertos: int
    total: int
    porcentaje: int
    fecha: datetime


class DocenteIngresoEntrada(BaseModel):
    """Credenciales de ingreso para el docente."""

    usuario: str = Field(min_length=1)
    contrasena: str = Field(min_length=1)


class DocenteSalida(BaseModel):
    """Representación pública del docente autenticado."""

    model_config = ConfigDict(from_attributes=True)

    usuario: str
