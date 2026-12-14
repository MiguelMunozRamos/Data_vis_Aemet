"""Estado compartido entre vistas (vistas coordinadas).

Fuente de verdad de la seleccion: el selectize "stations" de la barra lateral. Cualquier vista
puede cambiarla con ctx.set_sel([...ids...]) y todas las demas reaccionan porque leen ctx.sel().
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from .data import Dataset

# Paleta categorica (Okabe-Ito sin amarillo): distinguible en daltonismo
PALETTE = ["#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00", "#56B4E9", "#6A3D9A", "#555555"]
SELECT_COLOR = "#111111"
MUTED = "#B8BEC6"


@dataclass
class Ctx:
    data: Dataset
    sel: Callable[[], list]  # ids de estaciones seleccionadas
    years: Callable[[], tuple]  # (y0, y1) rango de anyos a analizar
    var: Callable[[], str]  # variable activa: tmed | tmax | tmin | prec
    base: Callable[[], tuple]  # periodo de referencia para anomalias
    set_sel: Callable[[list], None]  # actualiza la seleccion global


def station_color(ids: list[str]) -> dict[str, str]:
    """Color estable por estacion seleccionada (mismo color en todas las vistas)."""
    return {sid: PALETTE[i % len(PALETTE)] for i, sid in enumerate(ids)}
