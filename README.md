# Plataforma Lúdica de Inglés

## Descripción

Aplicación web educativa para el curso de **Inglés** dirigida a niños de primaria (6 a 10 años) y docentes de aula. Permite que los estudiantes practiquen vocabulario mediante actividades de selección múltiple bajo la mecánica **Racha diaria** (puntos diarios acumulativos por días consecutivos de práctica en hora de Colombia) y que el docente gestione el contenido y consulte el progreso de su clase.

## Funcionalidades

- **H1. Gestión de actividades:** El docente autenticado crea, consulta, actualiza y elimina actividades con al menos 5 preguntas de opción múltiple.
- **H2. Carga inicial automática:** Al iniciar con la base de datos vacía, se cargan 1 clase de ejemplo (`ING101`), 3 niños ficticios y 3 actividades iniciales de inglés.
- **H3. Entrada del niño:** El niño ingresa con el código de su clase, elige su alias y selecciona uno de los 6 avatares sin usar correo ni contraseña.
- **H4. Pantalla de juego:** El niño resuelve las preguntas con retroalimentación inmediata evaluada en el servidor y registra su intento al finalizar.
- **H5. Regla de Racha diaria:** La plataforma calcula la racha actual, la racha más larga y los puntos diarios (10 base + 5 por día consecutivo, máximo 35 por día) según la fecha de Colombia.
- **H6. Reporte de progreso:** El docente autenticado consulta por cada niño los intentos realizados, las actividades distintas completadas y el tiempo total de juego, con filtro por alias.

## Requisitos

- Python 3.11 o superior
- Git
- Entorno virtual de Python (`venv`)

## Ejecución local

1. Clonar el repositorio y entrar a la carpeta del proyecto:

```powershell
git clone https://github.com/ivanch1-23/plataforma-ludica.git
cd plataforma-ludica
```

2. Crear y activar el entorno virtual:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

3. Instalar las dependencias:

```powershell
pip install -r requirements.txt
```

4. Definir las variables de entorno en PowerShell:

```powershell
$env:SECRET_KEY = "[clave secreta para firmar sesiones]"
$env:DOCENTE_CONTRASENA = "[contraseña del docente]"
```

5. Iniciar el servidor de desarrollo:

```powershell
uvicorn app.main:app --reload
```

La aplicación queda disponible en `http://127.0.0.1:8000`.

## Pruebas

Para ejecutar la suite completa de pruebas automatizadas y la verificación de estilo:

```powershell
python -m pytest -v
ruff check .
```

## Despliegue

El despliegue continuo se realiza en **Render** utilizando la configuración de `render.yaml`. En la pestaña **Environment** del servicio se debe configurar la variable `DOCENTE_CONTRASENA` con la contraseña del docente (mientras que `SECRET_KEY` se genera automáticamente). Cada integración a `main` ejecuta el flujo de CI en GitHub Actions (`.github/workflows/ci.yml`) con `pytest` y `ruff`.

## Dirección pública

[https://plataforma-ludica-ee5t.onrender.com](https://plataforma-ludica-ee5t.onrender.com)

## Limitaciones conocidas

- En Render, la base de datos es SQLite almacenada en un disco temporal; en el plan gratuito ese disco se borra con cada despliegue y al reactivar el servicio después de una suspensión por inactividad, por lo que se pierden los intentos previos y el contenido inicial junto con el docente se crean nuevamente al iniciar.
- El endpoint `GET /api/actividades` es público en el MVP y expone el campo `respuesta_correcta` para facilitar la gestión del contenido, aunque las rutas de juego (`/api/actividades/{id}/jugar`) omiten la respuesta correcta.
- Al finalizar una actividad, el navegador envía el número de aciertos en `POST /api/intentos` y el servidor valida únicamente que los valores sean consistentes (`0 <= aciertos <= total`, `total >= 1`, `duracion_segundos >= 0`).
