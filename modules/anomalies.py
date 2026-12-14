"""Vista 2 - Mapa de calor de anomalias (anyo x mes).  Responsable: persona 3.

Tareas: T4 (detectar meses/anyos anomalos), T5 (ver el patron estacional del cambio).
Codificacion: celda = (anyo, mes) en una matriz; color divergente centrado en 0 (anomalia respecto
al periodo de referencia). Temperatura: azul=frio, rojo=calido. Precipitacion: marron=seco, verde-azul=humedo.
Interaccion: estacion foco (o media de la seleccion), periodo de referencia (global), tooltip.
"""
from __future__ import annotations

import numpy as np
import plotly.graph_objects as go
from shiny import module, reactive, ui
from shinywidgets import output_widget, render_plotly

from .data import MONTHS_ES, VARS, anomalies
from .state import Ctx

MEAN_KEY = "__mean__"


@module.ui
def anomalies_ui():
    return ui.card(
        ui.card_header("2 · Anomalías mensuales respecto a la referencia"),
        ui.input_select("focus", None, {MEAN_KEY: "Media de la selección"}),
        output_widget("plot"),
        full_screen=True,
    )


@module.server
def anomalies_server(input, output, session, ctx: Ctx):
    @reactive.effect
    def _update_choices():
        sel = ctx.sel()
        choices = {MEAN_KEY: "Media de la selección"}
        choices.update({sid: ctx.data.name_of.get(sid, sid) for sid in sel})
        with reactive.isolate():
            cur = input.focus()
        ui.update_select("focus", choices=choices, selected=cur if cur in choices else MEAN_KEY)

    @render_plotly
    def plot():
        var, sel = ctx.var(), ctx.sel()
        y0, y1 = ctx.years()
        focus = input.focus() or MEAN_KEY
        label, unit, _ = VARS[var]
        a = anomalies(ctx.data.monthly, var, ctx.base(), y0, y1)
        ids = sel if focus == MEAN_KEY else [focus]
        a = a[a["indicativo"].isin(ids)]
        title = "media de la selección" if focus == MEAN_KEY else ctx.data.name_of.get(focus, focus)
        z = a.pivot_table(index="year", columns="month", values="anom", aggfunc="mean").reindex(columns=range(1, 13))
        fig = go.Figure()
        if z.empty or np.isnan(z.values).all():
            fig.add_annotation(text="Sin datos para la selección actual", xref="paper", yref="paper",
                               x=0.5, y=0.5, showarrow=False)
        else:
            lim = float(np.nanpercentile(np.abs(z.values), 98)) or 1.0  # simetrico, robusto a outliers
            fig.add_heatmap(
                x=MONTHS_ES, y=z.index.astype(str), z=z.values, zmid=0, zmin=-lim, zmax=lim,
                colorscale="RdBu_r" if var != "prec" else "BrBG",
                colorbar=dict(title=f"Anomalía<br>({unit})"),
                hovertemplate="%{y} · %{x}<br>anomalía: %{z:+.1f} " + unit + "<extra></extra>",
                xgap=1, ygap=1,
            )
        fig.update_layout(
            template="plotly_white", margin=dict(l=10, r=10, t=34, b=10), height=360,
            yaxis=dict(autorange="reversed", type="category", title=None), xaxis_title=None,
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            title=dict(text=f"{label}: {title}", font=dict(size=13), x=0.01, y=0.97, yanchor="top"),
        )
        return fig
