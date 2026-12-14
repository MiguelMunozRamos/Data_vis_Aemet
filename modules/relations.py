"""Vista 3 - Altitud vs clima (dispersion).  Responsable: persona 4.

Tareas: T6 (relacion altitud-clima), T7 (estaciones atipicas), T8 (seleccionar un subconjunto para
analizarlo en las demas vistas).
Codificacion: posicion X = altitud, Y = Tª media o precipitacion anual; color (secuencial) = tendencia
de calentamiento en °C/decada. Una marca = una estacion.
Interaccion: seleccion por caja/lazo -> actualiza la seleccion GLOBAL (vistas coordinadas), tooltip,
cambio de variable del eje Y, zoom.
"""
from __future__ import annotations

import plotly.graph_objects as go
from shiny import module, reactive, ui
from shinywidgets import output_widget, render_plotly

from .data import station_summary
from .selection import SelectionReader
from .state import SELECT_COLOR, Ctx

YVARS = {"mean": "Temperatura media del periodo (°C)", "prec": "Precipitación anual media (mm)"}


@module.ui
def relations_ui():
    return ui.card(
        ui.card_header("3 · Altitud, clima y tendencia (una marca = una estación)"),
        ui.input_select("yvar", None, YVARS),
        output_widget("plot"),
        ui.p("Arrastra sobre el gráfico (caja o lazo) para seleccionar estaciones: se actualizan el resto de vistas.",
             class_="text-muted small mb-0"),
        full_screen=True,
    )


@module.server
def relations_server(input, output, session, ctx: Ctx):
    @reactive.calc
    def summary():
        y0, y1 = ctx.years()
        return station_summary(ctx.data.monthly, y0, y1).reset_index(drop=True)

    @render_plotly
    def plot():
        s, yv = summary(), input.yvar()
        with reactive.isolate():  # la seleccion se pinta con un efecto aparte, sin redibujar todo
            sel = ctx.sel()
        fig = go.Figure(go.Scatter(
            x=s["altitud"], y=s[yv], mode="markers", customdata=s[["nombre", "provincia", "trend"]],
            marker=dict(size=11, color=s["trend"], colorscale="YlOrRd", showscale=True,
                        colorbar=dict(title="Tendencia<br>°C/década", thickness=12, len=0.7, y=0.35),
                        line=dict(width=[2.5 if i in sel else 0.5 for i in s["indicativo"]],
                                  color=[SELECT_COLOR if i in sel else "white" for i in s["indicativo"]])),
            hovertemplate="<b>%{customdata[0]}</b> (%{customdata[1]})<br>altitud: %{x:.0f} m<br>"
                          + ("Tª media: %{y:.1f} °C" if yv == "mean" else "precipitación: %{y:.0f} mm")
                          + "<br>tendencia: %{customdata[2]:+.2f} °C/década<extra></extra>",
        ))
        fig.update_layout(
            template="plotly_white", margin=dict(l=10, r=10, t=10, b=10), height=340, dragmode="select",
            xaxis_title="Altitud (m)", yaxis_title=YVARS[yv],
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        )
        return fig

    reader = SelectionReader(lambda: input.plot_selected())

    @reactive.effect
    def _push_selection():  # grafico -> seleccion global
        idx = reader.poll()
        if idx is None:
            return
        s = summary()
        ids = [s["indicativo"].iloc[i] for i in idx if i < len(s)]
        if ids:
            ctx.set_sel(ids)

    @reactive.effect
    async def _highlight():  # seleccion global -> contorno oscuro en el grafico (sin redibujarlo)
        sel = ctx.sel()
        ids = list(summary()["indicativo"])
        try:
            w = plot.widget
            with w.batch_update():
                w.data[0].marker.line.width = [2.5 if i in sel else 0.5 for i in ids]
                w.data[0].marker.line.color = [SELECT_COLOR if i in sel else "white" for i in ids]
        except Exception:
            pass
        if reader.own_ids(ids) != set(sel):  # la seleccion vino de otra vista: quitar caja y atenuado propios
            await session.send_custom_message("clear_plot_selection", {"id": session.ns("plot")})
            reader.forget()
