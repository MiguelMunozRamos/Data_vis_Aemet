"""Vista 4 - Agrupacion de estaciones por regimen climatico (extra: algoritmo de analisis).
Responsable: persona 5.

Tareas: T9 (descubrir grupos de estaciones con clima parecido), T10 (caracterizar cada grupo).
Algoritmo: perfil climatico de cada estacion (12 Tª medias + 12 precipitaciones mensuales) ->
estandarizacion -> PCA (2 componentes, solo para la proyeccion) -> k-means con k elegido por el usuario
(los clusters se calculan en el espacio estandarizado completo, no en el 2D).
Codificacion: proyeccion PCA 2D con color categorico = cluster; panel derecho: ciclo anual de Tª
medio por cluster (lineas, mismo color).
Interaccion: k (2-6), seleccion por caja/lazo -> seleccion GLOBAL, tooltip.
"""
from __future__ import annotations

import plotly.graph_objects as go
from plotly.subplots import make_subplots
from shiny import module, reactive, ui
from shinywidgets import output_widget, render_plotly
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

from .data import MONTHS_ES, climate_profiles
from .selection import SelectionReader
from .state import PALETTE, SELECT_COLOR, Ctx


@module.ui
def clusters_ui():
    return ui.card(
        ui.card_header("4 · Regímenes climáticos (k-means sobre el perfil anual)"),
        ui.input_slider("k", "Número de grupos (k)", min=2, max=6, value=4, step=1),
        output_widget("plot"),
        ui.p("Cada grupo reúne estaciones con ciclo anual de temperatura y precipitación parecido.",
             class_="text-muted small mb-0"),
        full_screen=True,
    )


@module.server
def clusters_server(input, output, session, ctx: Ctx):
    @reactive.calc
    def model():
        y0, y1 = ctx.years()
        prof = climate_profiles(ctx.data.monthly, y0, y1)
        k = min(int(input.k()), len(prof))
        X = StandardScaler().fit_transform(prof.values)
        labels = KMeans(n_clusters=k, n_init=10, random_state=0).fit_predict(X)
        xy = PCA(n_components=2, random_state=0).fit_transform(X)
        out = prof.copy()
        out["cluster"] = labels
        out["pc1"], out["pc2"] = xy[:, 0], xy[:, 1]
        out["nombre"] = [ctx.data.name_of.get(i, i) for i in out.index]
        return out.reset_index()

    @render_plotly
    def plot():
        m = model()
        with reactive.isolate():
            sel = ctx.sel()
        fig = make_subplots(rows=1, cols=2, column_widths=[0.55, 0.45], horizontal_spacing=0.12,
                            subplot_titles=("Proyección PCA", "Ciclo anual de Tª por grupo"))
        # un unico trace de puntos (para que los indices de seleccion coincidan con las filas de `m`)
        fig.add_trace(go.Scatter(
            x=m["pc1"], y=m["pc2"], mode="markers", customdata=m[["nombre", "cluster"]],
            marker=dict(size=11, color=[PALETTE[c % len(PALETTE)] for c in m["cluster"]],
                        line=dict(width=[2.5 if i in sel else 0.5 for i in m["indicativo"]],
                                  color=[SELECT_COLOR if i in sel else "white" for i in m["indicativo"]])),
            hovertemplate="<b>%{customdata[0]}</b><br>grupo %{customdata[1]}<extra></extra>", showlegend=False,
        ), row=1, col=1)
        tcols = [f"t{i}" for i in range(1, 13)]
        for c, g in m.groupby("cluster"):
            fig.add_trace(go.Scatter(
                x=MONTHS_ES, y=g[tcols].mean().values, mode="lines+markers", name=f"Grupo {c} (n={len(g)})",
                line=dict(color=PALETTE[c % len(PALETTE)], width=2), marker=dict(size=4),
                hovertemplate="%{y:.1f} °C<extra>Grupo " + str(c) + "</extra>",
            ), row=1, col=2)
        fig.update_xaxes(title_text="Componente 1", row=1, col=1)
        fig.update_yaxes(title_text="Componente 2", row=1, col=1)
        fig.update_yaxes(title_text="Tª media (°C)", row=1, col=2)
        fig.update_xaxes(tickmode="array", tickvals=MONTHS_ES[::2], tickangle=0, row=1, col=2)
        fig.update_layout(template="plotly_white", margin=dict(l=10, r=10, t=30, b=10), height=340, dragmode="select",
                          legend=dict(orientation="h", y=-0.25), paper_bgcolor="rgba(0,0,0,0)",
                          plot_bgcolor="rgba(0,0,0,0)")
        return fig

    reader = SelectionReader(lambda: input.plot_selected())

    @reactive.effect
    def _push_selection():
        idx = reader.poll()
        if idx is None:
            return
        m = model()
        # solo el primer trace tiene un punto por estacion; ignoramos indices fuera de rango
        ids = [m["indicativo"].iloc[i] for i in idx if i < len(m)]
        if ids:
            ctx.set_sel(ids)

    @reactive.effect
    async def _highlight():  # seleccion global -> contorno oscuro en el grafico (sin redibujarlo)
        sel = ctx.sel()
        ids = list(model()["indicativo"])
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
