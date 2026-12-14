"""Descarga datos climatologicos diarios de AEMET OpenData y genera data/aemet_daily.parquet.

Uso tipico (una sola persona del grupo, con su API key en .env):

    python scripts/download_aemet.py --start 2015 --end 2025 --max-per-province 2

El script es REANUDABLE: cada trozo (estacion + semestre) se guarda en data/raw_cache/
y no se vuelve a pedir si ya existe. Si se corta (limite de 50 peticiones/min, red...),
basta con volver a lanzarlo.

Notas sobre la API (verificar en https://opendata.aemet.es/dist/index.html):
  * Cada consulta es en dos pasos: la primera devuelve {"datos": <url>} y la segunda esa URL.
  * Cabecera de autenticacion: api_key
  * Diarios por estacion: rango maximo de ~6 meses por peticion (por eso se trocea).
  * Limite de peticiones: 50/min (se respeta con --sleep).
  * Los numeros vienen como texto con coma decimal; la precipitacion inapreciable es "Ip".
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

import pandas as pd
import requests

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:  # python-dotenv es opcional
    pass

BASE = os.environ.get("AEMET_BASE_URL", "https://opendata.aemet.es/opendata/api")  # sobreescribible para pruebas
ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "data" / "raw_cache"
OUT = ROOT / "data" / "aemet_daily.parquet"
STATIONS_OUT = ROOT / "data" / "stations.parquet"

NUMERIC_COLS = ["tmed", "prec", "tmin", "tmax", "velmedia", "racha", "sol", "presMax", "presMin"]


class AemetClient:
    def __init__(self, api_key: str, sleep: float = 1.3, retries: int = 6):
        self.s = requests.Session()
        self.s.headers.update({"api_key": api_key, "cache-control": "no-cache"})
        self.sleep = sleep
        self.retries = retries

    def _get(self, url: str):
        for attempt in range(self.retries):
            time.sleep(self.sleep)
            try:
                r = self.s.get(url, timeout=60)
            except requests.RequestException as e:
                wait = 5 * (attempt + 1)
                print(f"  red: {e}; reintento en {wait}s", file=sys.stderr)
                time.sleep(wait)
                continue
            if r.status_code == 429:
                wait = 20 * (attempt + 1)
                print(f"  429 (limite). Espero {wait}s", file=sys.stderr)
                time.sleep(wait)
                continue
            if r.status_code == 401:
                sys.exit("API key rechazada (401). Revisa AEMET_API_KEY en .env")
            return r
        return None

    def query(self, endpoint: str):
        """Doble llamada de AEMET. Devuelve la lista de registros o None si no hay datos."""
        r = self._get(f"{BASE}/{endpoint}")
        if r is None:
            return None
        try:
            meta = r.json()
        except ValueError:
            return None
        if meta.get("estado") == 404:  # "No hay datos que satisfagan esos criterios"
            return []
        if "datos" not in meta:
            print(f"  respuesta inesperada: {meta}", file=sys.stderr)
            return None
        r2 = self._get(meta["datos"])
        if r2 is None:
            return None
        try:
            return r2.json()
        except ValueError:
            return None


def get_stations(client: AemetClient) -> pd.DataFrame:
    cache = CACHE / "inventario.json"
    if cache.exists():
        data = json.loads(cache.read_text(encoding="utf-8"))
    else:
        data = client.query("valores/climatologicos/inventarioestaciones/todasestaciones")
        if not data:
            sys.exit("No se pudo descargar el inventario de estaciones.")
        cache.write_text(json.dumps(data), encoding="utf-8")
    df = pd.DataFrame(data)
    # latitud/longitud vienen como "403043N" / "034040W" (grados, minutos, segundos)
    df["lat"] = df["latitud"].map(_dms)
    df["lon"] = df["longitud"].map(_dms)
    df["altitud"] = pd.to_numeric(df["altitud"], errors="coerce")
    return df


def _dms(s):
    try:
        s = str(s).strip()
        hemi = s[-1]
        v = int(s[:-1])
        deg, minute, sec = v // 10000, (v // 100) % 100, v % 100
        val = deg + minute / 60 + sec / 3600
        return -val if hemi in "SW" else val
    except Exception:
        return None


def pick_stations(inv: pd.DataFrame, max_per_province: int) -> pd.DataFrame:
    """Estaciones sinopticas (con indsinop): suelen ser las principales y de series largas.
    Se queda con hasta N por provincia, intentando variar la altitud."""
    inv = inv[inv["indsinop"].astype(str).str.strip().ne("")].copy()
    picked = []
    for _, g in inv.groupby("provincia"):
        g = g.sort_values("altitud")
        if len(g) <= max_per_province:
            picked.append(g)
        else:
            idx = [round(i * (len(g) - 1) / (max_per_province - 1)) for i in range(max_per_province)] \
                if max_per_province > 1 else [len(g) // 2]
            picked.append(g.iloc[sorted(set(idx))])
    return pd.concat(picked)


def half_year_chunks(y0: int, y1: int):
    for y in range(y0, y1 + 1):
        yield f"{y}-01-01T00:00:00UTC", f"{y}-06-30T23:59:59UTC"
        yield f"{y}-07-01T00:00:00UTC", f"{y}-12-31T23:59:59UTC"


def clean_daily(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["fecha"] = pd.to_datetime(df["fecha"], errors="coerce")
    for c in NUMERIC_COLS:
        if c in df.columns:
            s = df[c].astype(str).str.replace(",", ".", regex=False).replace({"Ip": "0.0", "Acum": None, "Varias": None})
            df[c] = pd.to_numeric(s, errors="coerce")
    keep = ["fecha", "indicativo", "nombre", "provincia", "altitud", "tmed", "tmin", "tmax", "prec", "velmedia", "racha", "sol"]
    df = df[[c for c in keep if c in df.columns]]
    df["altitud"] = pd.to_numeric(df["altitud"], errors="coerce")
    return df.dropna(subset=["fecha"])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--start", type=int, default=2015)
    ap.add_argument("--end", type=int, default=2025)
    ap.add_argument("--max-per-province", type=int, default=2)
    ap.add_argument("--max-stations", type=int, default=None, help="limite total (util para probar)")
    ap.add_argument("--min-coverage", type=float, default=0.8, help="descarta estaciones con menos cobertura de tmed")
    ap.add_argument("--sleep", type=float, default=1.3, help="segundos entre peticiones (50/min => >=1.2)")
    args = ap.parse_args()

    key = os.environ.get("AEMET_API_KEY")
    if not key or key.startswith("pon_aqui"):
        sys.exit("Falta AEMET_API_KEY (copia .env.example a .env y rellénala).")

    CACHE.mkdir(parents=True, exist_ok=True)
    client = AemetClient(key, sleep=args.sleep)

    inv = get_stations(client)
    sel = pick_stations(inv, args.max_per_province)
    if args.max_stations:
        sel = sel.head(args.max_stations)
    n_chunks = len(sel) * (args.end - args.start + 1) * 2
    print(f"{len(sel)} estaciones, ~{n_chunks} trozos, ~{n_chunks * 2 * args.sleep / 60:.0f} min la primera vez.")

    frames = []
    for i, (_, st) in enumerate(sel.iterrows(), 1):
        sid = st["indicativo"]
        print(f"[{i}/{len(sel)}] {sid} {st['nombre']} ({st['provincia']})")
        for a, b in half_year_chunks(args.start, args.end):
            f = CACHE / f"{sid}_{a[:10]}.json"
            if f.exists():
                recs = json.loads(f.read_text(encoding="utf-8"))
            else:
                recs = client.query(f"valores/climatologicos/diarios/datos/fechaini/{a}/fechafin/{b}/estacion/{sid}")
                if recs is None:  # fallo temporal: no cachear, se reintentara en la siguiente ejecucion
                    continue
                f.write_text(json.dumps(recs), encoding="utf-8")
            if recs:
                frames.append(pd.DataFrame(recs))

    if not frames:
        sys.exit("No se descargo ningun dato.")
    daily = clean_daily(pd.concat(frames, ignore_index=True))

    # cobertura por estacion y filtrado
    n_days = (pd.Timestamp(f"{args.end}-12-31") - pd.Timestamp(f"{args.start}-01-01")).days + 1
    cov = daily.groupby("indicativo")["tmed"].apply(lambda s: s.notna().sum() / n_days)
    good = cov[cov >= args.min_coverage].index
    print(f"Estaciones con cobertura >= {args.min_coverage:.0%}: {len(good)} de {cov.size}")
    daily = daily[daily["indicativo"].isin(good)]

    stations = inv[inv["indicativo"].isin(good)][["indicativo", "nombre", "provincia", "altitud", "lat", "lon"]]
    daily.to_parquet(OUT, index=False)
    stations.to_parquet(STATIONS_OUT, index=False)
    print(f"Escrito {OUT} ({len(daily):,} filas) y {STATIONS_OUT} ({len(stations)} estaciones)")


if __name__ == "__main__":
    main()
