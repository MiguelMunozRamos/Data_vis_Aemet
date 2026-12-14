"""Aplicacion Shiny for Python: exploracion interactiva del clima de España con datos de AEMET.

Ejecutar en local:   shiny run --reload app.py
Desplegar:           ver deploy/DEPLOY.md
"""
from pathlib import Path

from shiny import App, reactive, render, ui

from modules import data
from modules.anomalies import anomalies_server, anomalies_ui
from modules.clusters import clusters_server, clusters_ui
from modules.relations import relations_server, relations_ui
from modules.state import Ctx
from modules.timeline import timeline_server, timeline_ui

DS = data.load()
Y0, Y1 = DS.year_range
NAMES = DS.name_of
ORDER = DS.stations.sort_values("nombre")["indicativo"].tolist()
CHOICES = {sid: f"{NAMES[sid]} ({DS.stations.set_index('indicativo').loc[sid, 'provincia']})" for sid in ORDER}
# seleccion inicial: ciudades conocidas si existen; si no, las 5 primeras
PREFERRED = ["Madrid", "Barcelona", "Sevilla", "Bilbao", "Soria", "Almería"]
DEFAULT = [sid for sid in ORDER if any(p.lower() in NAMES[sid].lower() for p in PREFERRED)][:5] or ORDER[:5]

app_ui = ui.page_sidebar(
    ui.sidebar(
        ui.h5("Filtros globales"),
        ui.input_selectize("stations", "Estaciones", CHOICES, selected=DEFAULT, multiple=True,
                           options={"plugins": ["remove_button"], "placeholder": "Elige estaciones…"}),
        ui.input_action_button("clear", "Vaciar selección", class_="btn-sm btn-outline-secondary w-100"),
        ui.hr(),
        ui.input_slider("years", "Años analizados", min=Y0, max=Y1, value=(Y0, Y1), sep="", step=1),
        ui.input_radio_buttons("var", "Variable (vistas 1 y 2)", {k: v[0] for k, v in data.VARS.items()}, selected="tmed"),
        ui.input_slider("base", "Periodo de referencia (anomalías)", min=Y0, max=Y1, value=(Y0, min(Y0 + 9, Y1)),
                        sep="", step=1),
        ui.p("Las anomalías de la vista 2 se miden respecto al promedio mensual de este periodo.",
             class_="text-muted small"),
        width=320,
    ),
    ui.head_content(ui.include_js(Path(__file__).parent / "www" / "selection_bridge.js", method="inline")),
    ui.output_ui("banner"),
    ui.layout_columns(
        timeline_ui("tl"), anomalies_ui("an"), relations_ui("rl"), clusters_ui("cl"),
        col_widths={"sm": 12, "xl": (6, 6, 6, 6)},
    ),
    title="Clima de España · AEMET",
    fillable=False,
)


def server(input, output, session):
    ctx = Ctx(
        data=DS,
        sel=lambda: list(input.stations() or []),
        years=lambda: tuple(input.years()),
        var=lambda: input.var(),
        base=lambda: tuple(input.base()),
        set_sel=lambda ids: ui.update_selectize("stations", selected=list(ids), session=session),
    )

    @render.ui
    def banner():
        if DS.is_demo:
            return ui.div(
                "⚠ Datos de DEMOSTRACIÓN (sintéticos). Ejecuta scripts/download_aemet.py para usar datos reales de AEMET.",
                class_="alert alert-warning py-2 mb-2")
        return ui.div(
            f"Fuente: AEMET OpenData · {len(DS.stations)} estaciones · {Y0}–{Y1}",
            class_="text-muted small mb-2")

    @reactive.effect
    @reactive.event(input.clear)
    def _clear():
        ctx.set_sel([])

    timeline_server("tl", ctx=ctx)
    anomalies_server("an", ctx=ctx)
    relations_server("rl", ctx=ctx)
    clusters_server("cl", ctx=ctx)


app = App(app_ui, server)
