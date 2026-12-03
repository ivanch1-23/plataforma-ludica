# STATE.md

Estado del proyecto. Léalo al iniciar cada sesión de trabajo y actualícelo al cerrarla.

## Estado actual

MVP completo, versión 1.0.0. Se implementaron la entrada del niño con sesión firmada, la pantalla de juego con revisión de respuestas en el servidor, la mecánica Racha diaria en módulo aislado (`app/servicios/mecanica.py`), el acceso del docente con PBKDF2-SHA256, el reporte de progreso y la documentación de la versión 1.0 (`README.md`). Las 77 pruebas de `pytest -v` y `ruff check .` pasan sin errores.

## Decisiones

| Fecha | Decisión | Motivo |
| --- | --- | --- |
| 2026-11-23 | Usar la plantilla del curso con FastAPI | Es el stack definido para el proyecto |
| 2026-11-23 | Agregar endpoint GET /api/version | Exponer la versión oficial definida en app/proyecto.py de forma programática |
| 2026-11-25 | Adoptar las reglas exactas de `specs/respuestas-cliente.md` (Racha diaria) en `specs/spec.md` | Prevalecen sobre los supuestos previos de `specs/dudas-encargo.md` y fijan criterios verificables |
| 2026-11-25 | Separar validaciones de entrada/salida en `app/esquemas.py` y lógica CRUD en `app/servicios/actividades.py` | Mantiene las rutas libres de lógica de negocio y garantiza respuestas 422 automáticas con Pydantic |
| 2026-11-25 | Guardar `opciones` en columna JSON y eliminar preguntas desde el servicio en `PUT` y `DELETE` | Permite almacenar listas en SQLite/PostgreSQL y asegura consistencia sin depender de cascadas SQL |
| 2026-11-25 | Verificar si existe al menos una `Clase` antes de insertar en `cargar_datos_iniciales` | Hace la carga inicial idempotente ante reinicios y redespliegues en Render |
| 2026-12-03 | Usar `SessionMiddleware` de Starlette firmado con `SECRET_KEY` | Evita que el cliente manipule la sesión del niño o del docente |
| 2026-12-03 | Evaluar respuestas en el servidor y guardar `Intento.fecha` en hora de Colombia (`Column(DateTime)`) | Impide exponer respuestas correctas antes de responder y evita desfases UTC en la racha diaria |
| 2026-12-03 | Almacenar contraseñas con PBKDF2-SHA256 (600 000 iteraciones y sal de 16 bytes) desde `DOCENTE_CONTRASENA` | Protege las credenciales del docente sin escribir secretos en el código |

## Siguiente paso

Publicar la etiqueta `v1.0` y, opcionalmente, implementar las actividades extra (columna de mecánica en el reporte y exportación a CSV).
