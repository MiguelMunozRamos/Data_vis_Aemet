"""Utilidad compartida: leer la seleccion (caja/lazo) que el usuario hace en un grafico Plotly.

El navegador la envia con www/selection_bridge.js: para un grafico de id "<ns>-plot" crea el input
"<ns>-plot_selected" (lista de indices del trace 0). Dentro de un modulo se lee como
`input.plot_selected()`. Se hizo asi porque es estable entre versiones de plotly/shinywidgets.
"""
from __future__ import annotations

from typing import Callable


class SelectionReader:
    """Devuelve los indices seleccionados SOLO cuando cambian (evita bucles y pisar ediciones manuales)."""

    def __init__(self, read_input: Callable[[], object]):
        self.read_input = read_input
        self._last = None

    def poll(self) -> list[int] | None:
        """Llamar dentro de un reactive.effect. None = nada nuevo que aplicar."""
        raw = self.read_input()  # si el input aun no existe, Shiny cancela silenciosamente el efecto
        cur = tuple(sorted(int(i) for i in (raw or [])))
        if cur == self._last:
            return None
        self._last = cur
        return list(cur) if cur else None  # deseleccionar no vacia la seleccion global

    def own_ids(self, ids) -> set:
        """Estaciones que corresponden a la ultima caja dibujada en ESTE grafico."""
        return {ids[i] for i in (self._last or ()) if i < len(ids)}

    def forget(self) -> None:
        self._last = None
