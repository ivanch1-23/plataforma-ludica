(() => {
  const zonaJuego = document.getElementById("zona-juego");
  if (!zonaJuego) return;

  const actividadId = Number(zonaJuego.dataset.actividadId);
  const estadoEl = document.getElementById("estado-progreso");
  const enunciadoEl = document.getElementById("enunciado");
  const opcionesEl = document.getElementById("opciones");
  const retroEl = document.getElementById("retroalimentacion");
  const btnSiguiente = document.getElementById("btn-siguiente");
  const zonaResumen = document.getElementById("zona-resumen");
  const resumenTexto = document.getElementById("resumen-texto");

  let preguntas = [];
  let indice = 0;
  let aciertos = 0;
  const inicioMs = Date.now();

  function mostrarPregunta() {
    const pregunta = preguntas[indice];
    estadoEl.textContent = `Pregunta ${indice + 1} de ${preguntas.length}`;
    enunciadoEl.textContent = pregunta.enunciado;
    retroEl.textContent = "";
    retroEl.className = "retroalimentacion";
    btnSiguiente.hidden = true;
    opcionesEl.innerHTML = "";

    for (const opcion of pregunta.opciones) {
      const boton = document.createElement("button");
      boton.type = "button";
      boton.className = "boton";
      boton.textContent = opcion;
      boton.addEventListener("click", () => enviarRespuesta(pregunta.id, opcion));
      opcionesEl.appendChild(boton);
    }
  }

  async function enviarRespuesta(preguntaId, opcion) {
    for (const btn of opcionesEl.querySelectorAll("button")) {
      btn.disabled = true;
    }

    const res = await fetch(`/api/actividades/${actividadId}/respuestas`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ pregunta_id: preguntaId, respuesta: opcion }),
    });
    const datos = await res.json();

    if (datos.correcta) {
      aciertos += 1;
      retroEl.textContent = "¡Muy bien!";
      retroEl.className = "retroalimentacion correcta";
    } else {
      retroEl.textContent = `Respuesta correcta: ${datos.respuesta_correcta}`;
      retroEl.className = "retroalimentacion incorrecta";
    }

    btnSiguiente.textContent =
      indice + 1 < preguntas.length ? "Siguiente pregunta" : "Finalizar actividad";
    btnSiguiente.hidden = false;
  }

  async function finalizar() {
    const duracionSegundos = Math.max(1, Math.round((Date.now() - inicioMs) / 1000));
    await fetch("/api/intentos", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        actividad_id: actividadId,
        aciertos,
        total: preguntas.length,
        duracion_segundos: duracionSegundos,
      }),
    });
    const progresoRes = await fetch("/api/progreso");
    let textoRacha = "";
    if (progresoRes.ok) {
      const prog = await progresoRes.json();
      textoRacha = ` Racha actual: ${prog.racha_actual} día(s) | Racha más larga: ${prog.racha_mas_larga} | Puntos: ${prog.puntos}.`;
    }
    zonaJuego.hidden = true;
    resumenTexto.textContent = `Obtuviste ${aciertos} de ${preguntas.length} aciertos.${textoRacha}`;
    zonaResumen.hidden = false;
  }

  btnSiguiente.addEventListener("click", () => {
    indice += 1;
    if (indice < preguntas.length) {
      mostrarPregunta();
    } else {
      finalizar();
    }
  });

  async function iniciar() {
    const res = await fetch(`/api/actividades/${actividadId}/jugar`);
    if (!res.ok) {
      estadoEl.textContent = "No se pudo cargar la actividad.";
      return;
    }
    const actividad = await res.json();
    preguntas = actividad.preguntas;
    mostrarPregunta();
  }

  iniciar();
})();
