# Clima de España · AEMET — Proyecto de Visualización de Datos (DV 2026/2027)

Herramienta interactiva (Shiny for Python + Plotly) para explorar la evolución del clima en las
estaciones de AEMET. Cuatro vistas coordinadas:

| # | Vista | Idioma | Responsable |
|---|-------|--------|-------------|
| 1 | Evolución temporal | líneas | persona 2 · `modules/timeline.py` |
| 2 | Anomalías mensuales | mapa de calor año × mes | persona 3 · `modules/anomalies.py` |
| 3 | Altitud, clima y tendencia | dispersión con selección | persona 4 · `modules/relations.py` |
| 4 | Regímenes climáticos | PCA + k-means + líneas | persona 5 · `modules/clusters.py` |

Persona 1 es responsable de `modules/data.py`, `modules/state.py`, `app.py` y los scripts de datos.
La selección de estaciones es **global**: elegirlas en la barra lateral, o con una caja/lazo en las vistas 3 y 4,
actualiza todas las vistas.

## Arranque rápido (5 minutos)

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python scripts/make_demo_data.py                        # datos SINTÉTICOS para desarrollar ya
shiny run --reload app.py                               # http://127.0.0.1:8000
```

Mientras no exista `data/aemet_daily.parquet`, la app usa los datos de demostración y muestra un aviso
amarillo. **La entrega final debe usar datos reales.**

## Datos reales de AEMET

1. Pide una API key gratuita: <https://opendata.aemet.es/centrodedescargas/altaUsuario> (llega por email).
2. `cp .env.example .env` y pega la clave en `AEMET_API_KEY` (el `.env` nunca se sube a Git).
3. Una sola persona ejecuta (la primera vez tarda del orden de 1-2 horas por el límite de 50 peticiones/min;
   es reanudable, si se corta se vuelve a lanzar):
   ```bash
   python scripts/download_aemet.py --start 2015 --end 2025 --max-per-province 2
   ```
4. Genera `data/aemet_daily.parquet` y `data/stations.parquet`. Se suben a Git (son pequeños) y el resto del
   equipo los usa sin llamar a la API. La app publicada **no** llama a la API.

Prueba rápida antes de la descarga completa: `--max-stations 5 --start 2023 --end 2024`.

## Estructura

```
app.py                    layout global + filtros + conexión de módulos
modules/data.py           carga, agregaciones y cálculos (única puerta de entrada a los datos)
modules/state.py          contexto compartido (selección, años, variable) y paleta
modules/selection.py      lectura de selecciones de gráficos Plotly
modules/{timeline,anomalies,relations,clusters}.py   una vista por fichero
www/selection_bridge.js   puente navegador → Python para las selecciones por caja/lazo
scripts/                  descarga de AEMET y generador de datos de demo
data/                     parquet (no se suben las cachés crudas)
report/                   borradores del informe, reparto y declaración de uso de IA
deploy/DEPLOY.md          publicación en shinyapps.io o Posit Connect Cloud
```

## Cómo añadir o cambiar una vista

Cada módulo recibe un `Ctx` (`modules/state.py`) con: `ctx.sel()` (estaciones seleccionadas),
`ctx.years()`, `ctx.var()`, `ctx.base()`, `ctx.data` y `ctx.set_sel(ids)`. Para que una vista seleccione:
`@render_plotly` + `SelectionReader(lambda: input.plot_selected())` (ver `relations.py`). El gráfico debe tener una
marca por estación en el trace 0 y el output llamarse `plot`.

## Flujo de trabajo en Git

- `main` siempre arranca. Una rama por persona (`vista-timeline`, `vista-anomalias`…), PR revisado por otra persona.
- Cada persona edita **solo su módulo**; los cambios en `app.py`, `data.py` o `state.py` se hablan antes.
- Nunca subir `.env` ni la API key.
