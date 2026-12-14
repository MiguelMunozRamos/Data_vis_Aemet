# Publicar la app (requisito del enunciado)

Opciones permitidas para Shiny: **shinyapps.io** o **Posit Connect Cloud**. Comprobad siempre la guía oficial
actual, que puede cambiar: <https://shiny.posit.co/py/docs/deploy-cloud.html>.

## Antes de desplegar
- `data/aemet_daily.parquet` y `data/stations.parquet` deben estar en la carpeta (la app los lee al arrancar).
- No hace falta la API key en producción: la app no llama a AEMET. **No subáis `.env`.**
- Probad en limpio: `pip install -r requirements.txt && shiny run app.py`.

## Opción A · shinyapps.io (CLI)
1. Crea cuenta en <https://www.shinyapps.io/> y copia el token y el secreto (Account → Tokens).
2. Instala la herramienta y registra la cuenta:
   ```bash
   pip install rsconnect-python
   rsconnect add --account TU_CUENTA --name shinyapps --token TU_TOKEN --secret TU_SECRETO
   ```
3. Despliega desde la raíz del proyecto (excluyendo lo que sobra):
   ```bash
   rsconnect deploy shiny . --name shinyapps --title "clima-aemet" \
     --exclude ".env" --exclude "data/raw_cache/*" --exclude "report/*" --exclude ".venv/*"
   ```
4. Copia la URL resultante al informe. Con la cuenta gratuita hay límites de memoria y horas activas:
   si la app tarda en arrancar, reducid estaciones/años en los datos.

## Opción B · Posit Connect Cloud
1. Subid el proyecto a un repositorio de GitHub (público o con acceso concedido).
2. En <https://connect.posit.cloud/> → *Publish* → *Shiny* → elegid repo, rama y `app.py`. Detecta `requirements.txt`.
3. Copiad la URL al informe.

## Si falla
- `ModuleNotFoundError`: falta algo en `requirements.txt` (tiene que haber un `pyarrow`, `scikit-learn`…).
- Pantalla en blanco / timeout: mirad los logs del despliegue; probablemente demasiada memoria o datos pesados.
- Las selecciones por caja/lazo dependen de `www/selection_bridge.js`: comprobad que se despliega la carpeta `www/`.
