"""Genera datos SINTETICOS con el mismo esquema que aemet_daily.parquet.

Sirve para que todo el equipo pueda desarrollar y probar la app desde el primer dia,
sin API key. NO usar en la entrega final: la app avisa si esta usando datos de demo.

    python scripts/make_demo_data.py            # escribe data/demo_daily.parquet y data/demo_stations.parquet
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
rng = np.random.default_rng(42)

# (id, nombre, provincia, altitud m, lat, lon, tmed anual aprox, amplitud estacional, precip anual mm aprox)
ST = [
    ("A001", "A Coruña", "A Coruña", 58, 43.37, -8.42, 14.5, 4.5, 1000),
    ("A002", "Bilbao", "Bizkaia", 42, 43.30, -2.91, 14.8, 5.5, 1100),
    ("A003", "Santander", "Cantabria", 5, 43.46, -3.80, 14.6, 4.8, 1100),
    ("A004", "Pamplona", "Navarra", 459, 42.77, -1.65, 12.7, 7.5, 750),
    ("A005", "Zaragoza", "Zaragoza", 249, 41.66, -1.00, 15.5, 9.0, 330),
    ("A006", "Barcelona", "Barcelona", 6, 41.29, 2.07, 16.5, 7.0, 600),
    ("A007", "Madrid", "Madrid", 667, 40.41, -3.68, 15.0, 9.5, 430),
    ("A008", "Burgos", "Burgos", 891, 42.36, -3.62, 10.5, 8.0, 560),
    ("A009", "Soria", "Soria", 1082, 41.77, -2.48, 10.8, 8.5, 520),
    ("A010", "Teruel", "Teruel", 900, 40.35, -1.12, 11.5, 8.5, 380),
    ("A011", "Valencia", "Valencia", 11, 39.48, -0.37, 18.0, 7.0, 450),
    ("A012", "Murcia", "Murcia", 62, 37.98, -1.13, 18.5, 8.0, 300),
    ("A013", "Almería", "Almería", 21, 36.85, -2.38, 19.0, 6.0, 200),
    ("A014", "Granada", "Granada", 687, 37.18, -3.60, 15.5, 9.0, 360),
    ("A015", "Sevilla", "Sevilla", 34, 37.42, -5.88, 19.0, 9.0, 530),
    ("A016", "Badajoz", "Badajoz", 185, 38.88, -6.83, 17.0, 9.5, 460),
    ("A017", "Salamanca", "Salamanca", 790, 40.95, -5.50, 12.0, 8.5, 380),
    ("A018", "Palma", "Illes Balears", 8, 39.55, 2.74, 17.8, 7.5, 420),
    ("A019", "Las Palmas", "Las Palmas", 8, 27.93, -15.38, 21.5, 3.0, 110),
    ("A020", "Izaña", "S.C. Tenerife", 2371, 28.31, -16.50, 10.0, 7.0, 350),
    ("A021", "Navacerrada", "Madrid", 1894, 40.79, -4.01, 6.5, 8.5, 1300),
    ("A022", "León", "León", 916, 42.59, -5.65, 11.0, 8.0, 540),
]


def main():
    days = pd.date_range("2005-01-01", "2025-12-31", freq="D")
    doy = days.dayofyear.values
    years = (days.year.values - 2005) / 20.0
    frames = []
    for sid, nombre, prov, alt, lat, lon, tm, amp, pr in ST:
        trend = 1.3 * years + rng.normal(0, 0.15)  # calentamiento ~1.3 ºC en 20 anyos
        season = -amp * np.cos(2 * np.pi * (doy - 15) / 365.25)
        noise = rng.normal(0, 2.5, len(days))
        # persistencia: suavizado de ruido
        noise = pd.Series(noise).ewm(alpha=0.5).mean().values
        tmed = tm + season + trend + noise
        dtr = 8 + 0.15 * amp + rng.normal(0, 1.2, len(days))  # rango diario
        tmax, tmin = tmed + dtr / 2, tmed - dtr / 2
        wet = -np.cos(2 * np.pi * (doy - 10) / 365.25) * 0.4 + 0.6  # mas lluvia en invierno
        p_rain = np.clip(0.28 * (pr / 700) ** 0.4 * wet, 0.02, 0.6)
        rain = rng.random(len(days)) < p_rain
        amount = rng.gamma(0.9, pr / (365 * p_rain.mean() + 1e-9) * 1.0, len(days))
        prec = np.where(rain, amount, 0.0).round(1)
        vel = np.clip(rng.normal(3.0 + alt / 1500, 1.2, len(days)), 0, None).round(1)
        sol = np.clip(7 + 4 * np.cos(2 * np.pi * (doy - 172) / 365.25) - 5 * rain + rng.normal(0, 1.5, len(days)), 0, 14).round(1)
        df = pd.DataFrame({
            "fecha": days, "indicativo": sid, "nombre": nombre, "provincia": prov, "altitud": float(alt),
            "tmed": tmed.round(1), "tmin": tmin.round(1), "tmax": tmax.round(1), "prec": prec,
            "velmedia": vel, "racha": (vel * 2.2).round(1), "sol": sol,
        })
        # algunos huecos aleatorios para que la limpieza/NA se prueben
        mask = rng.random(len(days)) < 0.01
        df.loc[mask, ["tmed", "tmin", "tmax"]] = np.nan
        frames.append(df)
    daily = pd.concat(frames, ignore_index=True)
    stations = pd.DataFrame(ST, columns=["indicativo", "nombre", "provincia", "altitud", "lat", "lon", "_t", "_a", "_p"])
    stations = stations[["indicativo", "nombre", "provincia", "altitud", "lat", "lon"]]
    (ROOT / "data").mkdir(exist_ok=True)
    daily.to_parquet(ROOT / "data" / "demo_daily.parquet", index=False)
    stations.to_parquet(ROOT / "data" / "demo_stations.parquet", index=False)
    print(f"demo_daily.parquet: {len(daily):,} filas, {len(stations)} estaciones")


if __name__ == "__main__":
    main()
