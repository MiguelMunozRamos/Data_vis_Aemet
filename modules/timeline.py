"""Vista 1 - Evolucion temporal (lineas).  Responsable: persona 2.

Tareas: T1 (identificar tendencia), T2 (comparar estaciones), T3 (localizar anyos extremos).
Codificacion: posicion en eje X (tiempo) y Y (valor); color = estacion (maximo 8, canal categorico).
Interaccion: seleccion de estaciones y rango de anyos (global), agregacion anual/mensual,
zoom/pan y rango deslizante (en mensual), tooltip unificado.
"""
from __future__ import annotations

import plotly.graph_objects as go
from shiny import module, reactive, ui
from shinywidgets import output_widget, render_plotly

from .data import VARS, annual, monthly_series
from .state import MUTED, PALETTE, Ctx, station_color


@module.ui
def timeline_ui():
    return ui.card(
        ui.card_header("1 · Evolución temporal"),
        ui.layout_columns(
            ui.input_radio_buttons("agg", None, {"annual": "Anual", "monthly": "Mensual"}, inline=True),
            ui.input_switch("show_all", "Mostrar el resto de estaciones al fondo", value=True),
            col_widths=(5, 7),
        ),
        output_widget("plot"),
        full_screen=True,
    )


@module.server
def timeline_server(input, output, session, ctx: Ctx):
    @render_plotly
    def plot():
        sel, var = ctx.sel(), ctx.var()
        y0, y1 = ctx.years()
        label, unit, _ = VARS[var]
        df = (annual(ctx.data.monthly, var, y0, y1).rename(columns={"year": "x"}) if input.agg() == "annual"
              else monthly_series(ctx.data.monthly, var, y0, y1).rename(columns={"date": "x"}))
        fig = go.Figure()
        if input.show_all():  # contexto: el resto de estaciones, en gris tenue
            for sid, g in df[~df["indicativo"].isin(sel)].groupby("indicativo"):
                fig.add_scatter(x=g["x"], y=g["value"], mode="lines", line=dict(color=MUTED, width=0.7),
                                opacity=0.5, hoverinfo="skip", showlegend=False)
        colors = station_color(sel)
        for sid in sel[: len(PALETTE)]:
            g = df[df["indicativo"] == sid]
            if g.empty:
                continue
            fig.add_scatter(x=g["x"], y=g["value"], mode="lines+markers" if input.agg() == "annual" else "lines",
                            name=ctx.data.name_of.get(sid, sid), line=dict(color=colors[sid], width=2),
                            marker=dict(size=5),
                            hovertemplate="%{y:.1f} " + unit + "<extra>%{fullData.name}</extra>")
        fig.update_layout(
            template="plotly_white", margin=dict(l=10, r=10, t=40, b=10), height=360, hovermode="x unified",
            yaxis_title=f"{label} ({unit})", xaxis_title=None, legend=dict(orientation="h", y=1.02, yanchor="bottom"),
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        )
        if input.agg() == "monthly":
            fig.update_xaxes(rangeslider=dict(visible=True, thickness=0.08))
        if len(sel) > len(PALETTE):
            fig.add_annotation(text=f"Solo se muestran {len(PALETTE)} de {len(sel)} estaciones",
                               xref="paper", yref="paper", x=1, y=1.1, xanchor="right", showarrow=False)
        if not sel:
            fig.add_annotation(text="Selecciona estaciones en la barra lateral o en otra vista",
                               xref="paper", yref="paper", x=0.5, y=0.5, showarrow=False)
        return fig
