"""Capa de datos: carga, agregaciones y calculos reutilizables por todas las vistas.

Responsable: persona 1 (datos + integracion). Las vistas SOLO deben usar estas funciones,
nunca leer los ficheros directamente, para que todo el equipo vea los mismos numeros.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[1] / "data"

# variable -> (etiqueta, unidad, como se agrega de mensual a anual)
VARS = {
    "tmed": ("Temperatura media", "°C", "mean"),
    "tmax": ("Temperatura máxima media", "°C", "mean"),
    "tmin": ("Temperatura mínima media", "°C", "mean"),
    "prec": ("Precipitación", "mm", "sum"),
}
MONTHS_ES = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
MIN_DAYS_PER_MONTH = 20  # un mes con menos dias validos se considera hueco
MIN_MONTHS_PER_YEAR = 10  # un anyo con menos meses validos se considera hueco


@dataclass(frozen=True)
class Dataset:
    monthly: pd.DataFrame  # indicativo, nombre, provincia, altitud, year, month, tmed, tmax, tmin, prec
    stations: pd.DataFrame  # indicativo, nombre, provincia, altitud, lat, lon
    is_demo: bool

    @property
    def year_range(self) -> tuple[int, int]:
        return int(self.monthly["year"].min()), int(self.monthly["year"].max())

    @property
    def name_of(self) -> dict[str, str]:
        return dict(zip(self.stations["indicativo"], self.stations["nombre"]))


def _to_monthly(daily: pd.DataFrame) -> pd.DataFrame:
    d = daily.assign(year=daily["fecha"].dt.year, month=daily["fecha"].dt.month)
    g = d.groupby(["indicativo", "year", "month"])
    m = g.agg(tmed=("tmed", "mean"), tmax=("tmax", "mean"), tmin=("tmin", "mean"),
              prec=("prec", "sum"), n_t=("tmed", "count"), n_p=("prec", "count")).reset_index()
    m.loc[m["n_t"] < MIN_DAYS_PER_MONTH, ["tmed", "tmax", "tmin"]] = np.nan
    m.loc[m["n_p"] < MIN_DAYS_PER_MONTH, "prec"] = np.nan
    return m.drop(columns=["n_t", "n_p"])


@lru_cache(maxsize=1)
def load() -> Dataset:
    """Usa datos reales (aemet_daily.parquet) si existen; si no, los de demostracion."""
    real, demo = DATA_DIR / "aemet_daily.parquet", DATA_DIR / "demo_daily.parquet"
    if real.exists():
        daily, st, is_demo = pd.read_parquet(real), pd.read_parquet(DATA_DIR / "stations.parquet"), False
    elif demo.exists():
        daily, st, is_demo = pd.read_parquet(demo), pd.read_parquet(DATA_DIR / "demo_stations.parquet"), True
    else:
        raise FileNotFoundError(
            "No hay datos en data/. Ejecuta `python scripts/make_demo_data.py` (demo) "
            "o `python scripts/download_aemet.py` (datos reales de AEMET).")
    monthly = _to_monthly(daily)
    meta = st[["indicativo", "nombre", "provincia", "altitud"]]
    monthly = monthly.merge(meta, on="indicativo", how="left")
    return Dataset(monthly=monthly, stations=st.reset_index(drop=True), is_demo=is_demo)


# ---------------------------------------------------------------- agregaciones

def annual(monthly: pd.DataFrame, var: str, y0: int, y1: int) -> pd.DataFrame:
    """Valor anual por estacion. Temperaturas: media de los meses; precipitacion: total anual
    (media mensual x 12 si faltan algunos meses). Exige MIN_MONTHS_PER_YEAR meses validos."""
    m = monthly[monthly["year"].between(y0, y1)]
    g = m.groupby(["indicativo", "nombre", "year"])[var]
    out = pd.DataFrame({"mean": g.mean(), "n": g.count()}).reset_index()
    out["value"] = out["mean"] * (12 if VARS[var][2] == "sum" else 1)
    out.loc[out["n"] < MIN_MONTHS_PER_YEAR, "value"] = np.nan
    return out[["indicativo", "nombre", "year", "value"]]


def monthly_series(monthly: pd.DataFrame, var: str, y0: int, y1: int) -> pd.DataFrame:
    m = monthly[monthly["year"].between(y0, y1)].copy()
    m["date"] = pd.to_datetime(dict(year=m["year"], month=m["month"], day=1))
    m["value"] = m[var]
    return m[["indicativo", "nombre", "date", "year", "month", "value"]]


def anomalies(monthly: pd.DataFrame, var: str, base: tuple[int, int], y0: int, y1: int) -> pd.DataFrame:
    """Anomalia mensual = valor - media de ese mes en el periodo de referencia (por estacion)."""
    ref = monthly[monthly["year"].between(*base)].groupby(["indicativo", "month"])[var].mean().rename("ref")
    m = monthly[monthly["year"].between(y0, y1)].merge(ref, on=["indicativo", "month"], how="left")
    m["anom"] = m[var] - m["ref"]
    return m[["indicativo", "nombre", "year", "month", var, "ref", "anom"]]


def station_summary(monthly: pd.DataFrame, y0: int, y1: int) -> pd.DataFrame:
    """Una fila por estacion: altitud, Tª media, precipitacion anual y tendencia (°C/decada)."""
    t = annual(monthly, "tmed", y0, y1).dropna(subset=["value"])
    p = annual(monthly, "prec", y0, y1).dropna(subset=["value"])
    rows = []
    for sid, g in t.groupby("indicativo"):
        slope = np.polyfit(g["year"], g["value"], 1)[0] * 10 if len(g) >= 5 else np.nan
        rows.append((sid, g["value"].mean(), slope))
    s = pd.DataFrame(rows, columns=["indicativo", "mean", "trend"])
    s = s.merge(p.groupby("indicativo")["value"].mean().rename("prec"), on="indicativo", how="left")
    meta = monthly[["indicativo", "nombre", "provincia", "altitud"]].drop_duplicates("indicativo")
    return s.merge(meta, on="indicativo", how="left")


def climate_profiles(monthly: pd.DataFrame, y0: int, y1: int) -> pd.DataFrame:
    """Perfil climatico por estacion: 12 Tª medias mensuales + 12 precipitaciones mensuales
    (climatologia del periodo). Indice = indicativo; columnas t1..t12, p1..p12."""
    m = monthly[monthly["year"].between(y0, y1)]
    clim = m.groupby(["indicativo", "month"])[["tmed", "prec"]].mean().unstack("month")
    clim.columns = [f"{'t' if v == 'tmed' else 'p'}{mm}" for v, mm in clim.columns]
    return clim.dropna()
