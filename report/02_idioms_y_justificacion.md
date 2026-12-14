# Borrador del informe · Nivel 3 (idioms: codificación visual e interacción)

> El enunciado pide destacar las decisiones de codificación e interacción **justificadas por los datos y tareas**.
> Cada responsable de vista completa su sección con capturas. Plantilla por vista:
> *qué se codifica y con qué canal → por qué es efectivo para la tarea → interacción → limitaciones*.

## Vista 1 · Evolución temporal (persona 2)
- **Tareas:** T1, T2, T3. **Datos:** serie temporal por estación (fecha ordenada × valor cuantitativo).
- **Codificación:** líneas; posición X = tiempo, posición Y = valor (los canales más precisos para un atributo
  cuantitativo); color de matiz = estación (categórico, **máx. 8**, paleta Okabe-Ito apta para daltonismo).
  Las demás estaciones se dibujan en gris tenue como contexto.
- **Interacción:** selección de estaciones y de rango de años (filtrado global), alternar anual/mensual
  (agregación), rango deslizante en mensual (navegación), zoom/pan, tooltip unificado.
- **Limitaciones:** más de 8 estaciones no se distinguen por color → el gráfico lo avisa.
- Captura: [pegar] · Qué pregunta responde: Q1.

## Vista 2 · Anomalías (persona 3)
- **Tareas:** T4, T5. **Datos:** anomalía cuantitativa para la clave compuesta (año, mes).
- **Codificación:** matriz año × mes (el mes es cíclico → las filas comparan el mismo mes entre años);
  color **divergente centrado en 0** (azul-frío/rojo-cálido en temperatura; marrón-seco/verde-húmedo en
  precipitación) con límites simétricos (percentil 98) para que el 0 sea siempre el color neutro.
- **Interacción:** estación foco o media de la selección, periodo de referencia (cambia el 0), tooltip.
- **Limitaciones:** el color es un canal menos preciso que la posición → el tooltip da el valor exacto.
  Con periodos de referencia cortos el «0» es menos representativo (en AEMET las normales oficiales son 1991-2020).
- Captura: [pegar] · Q2.

## Vista 3 · Altitud y tendencia (persona 4)
- **Tareas:** T6, T7, T8. **Datos:** una fila por estación (altitud, Tª media, precipitación, tendencia).
- **Codificación:** dispersión; X = altitud, Y = Tª media o precipitación; color secuencial = tendencia
  (°C/década). Una marca = una estación → los atípicos se ven como puntos alejados.
- **Interacción:** **selección por caja/lazo que actualiza todas las vistas** (brushing & linking), cambio de
  variable del eje Y, zoom, tooltip. El resaltado de la selección global es un contorno oscuro.
- **Mapa:** no se usa un mapa porque la tarea no es espacial, sino la relación con la altitud. [Justificarlo
  si el profesor lo pregunta; si se añade un mapa, debe justificarse con una tarea concreta.]
- Captura: [pegar] · Q3, Q5.

## Vista 4 · Regímenes climáticos (persona 5)
- **Tareas:** T9, T10 (+ T8). **Datos:** perfil de 24 valores por estación → reducción de dimensionalidad.
- **Algoritmo:** estandarización → k-means (k elegido por el usuario) en el espacio completo; PCA 2D solo para
  proyectar. Los ejes de PCA no tienen unidades interpretables: lo que importa es la cercanía.
- **Codificación:** proyección con color categórico = grupo; panel de líneas con el ciclo anual medio por grupo
  (mismo color) para interpretar qué distingue a cada grupo.
- **Interacción:** k (2-6), selección por caja/lazo → selección global, tooltip.
- **Limitaciones:** k-means asume grupos compactos; con pocas estaciones los grupos pueden ser unitarios.
- Captura: [pegar] · Q4.

## Coordinación entre vistas (extra)
Una única selección de estaciones, mantenida en la barra lateral, es la fuente de verdad: todas las vistas la
leen; las vistas 3 y 4 pueden modificarla (brushing & linking). Los filtros de años y variable son globales.

## Nivel 4 · Implementación
Python 3 · Shiny for Python (programación reactiva) · Plotly (vía shinywidgets) · pandas · scikit-learn.
Datos preagregados y servidos desde un fichero Parquet (la app publicada no llama a la API).
[Documentar las decisiones de rendimiento: agregación mensual al arrancar, caché con `lru_cache`.]
