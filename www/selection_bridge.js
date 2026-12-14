// Puente Plotly -> Shiny: envia a Python los indices de los puntos seleccionados (caja/lazo).
// Para cada grafico Plotly con id "<ns>-plot" crea el input "<ns>-plot_selected" (array de enteros).
// Deseleccionar (doble clic) envia []. Solo se considera el trace 0 (un punto por estacion).
(function () {
  function bind(gd) {
    if (gd.__selBound || typeof gd.on !== "function") return;
    gd.__selBound = true;
    var host = gd.closest(".shiny-report-size, .html-widget, [id]");
    var id = host && host.id ? host.id : null;
    if (!id) return;
    var send = function (idx) {
      if (window.Shiny && Shiny.setInputValue) Shiny.setInputValue(id + "_selected", idx, { priority: "event" });
    };
    gd.on("plotly_selected", function (e) {
      var idx = e && e.points ? e.points.filter(function (p) { return p.curveNumber === 0; })
                                 .map(function (p) { return p.pointIndex; }) : [];
      send(idx);
    });
    gd.on("plotly_deselect", function () { send([]); });
  }
  // El servidor pide limpiar la seleccion nativa (caja + atenuado) de un grafico cuando la seleccion
  // global cambia desde OTRA vista; el resaltado de la seleccion global lo dibuja Python (contorno oscuro).
  function registerHandler() {
    if (!window.Shiny || !Shiny.addCustomMessageHandler) return setTimeout(registerHandler, 200);
    Shiny.addCustomMessageHandler("clear_plot_selection", function (m) {
      var host = document.getElementById(m.id);
      var gd = host && (host.classList.contains("js-plotly-plot") ? host : host.querySelector(".js-plotly-plot"));
      if (gd && window.Plotly) {
        Plotly.restyle(gd, { selectedpoints: [null] });
        Plotly.relayout(gd, { selections: [] });
      }
    });
  }
  registerHandler();

  // Los graficos se (re)crean cuando cambian los filtros: reenganchar periodicamente es barato y robusto.
  setInterval(function () {
    document.querySelectorAll(".js-plotly-plot").forEach(bind);
  }, 800);
})();
