# Borrador del informe · Niveles 1 y 2 (problema, datos y tareas)

> Borrador para que el grupo lo discuta, lo corrija y lo haga suyo. Los números concretos
> (nº de estaciones, años) se rellenan cuando haya datos reales. Lo que está entre [corchetes] es un hueco.

## 1. Caracterización del problema en el dominio de aplicación

**Dominio.** Climatología de España con series diarias de estaciones de la Agencia Estatal de Meteorología
(AEMET), obtenidas de AEMET OpenData ([periodo] · [n] estaciones).

**Usuarios (analistas).** Técnicos de climatología o planificación (p. ej. agricultura, gestión del agua,
turismo, urbanismo) que necesitan entender cómo cambia el clima y en qué estaciones, sin programar.

**Preguntas del analista** (formuladas en el dominio, aptas para visualización):

| ID | Pregunta |
|----|----------|
| Q1 | ¿Cómo ha evolucionado la temperatura (o la precipitación) en las estaciones que me interesan y cuáles cambian más deprisa? |
| Q2 | ¿Qué años y meses fueron anómalos respecto a lo habitual, y ocurre en la misma época del año? |
| Q3 | ¿Depende el clima y su tendencia de la altitud? ¿Hay estaciones que se salen del patrón? |
| Q4 | ¿Qué estaciones tienen un régimen climático parecido, y cómo es el ciclo anual de cada grupo? |
| Q5 | ¿Cómo se comparan entre sí las estaciones que acabo de elegir en todas esas dimensiones a la vez? |

Descartadas por ser mejor responderlas con una tabla: «¿cuál fue la temperatura máxima en Madrid el 3 de julio de 2022?».

## 2. Abstracción de datos

**Tipo de dataset:** tabla (items = observaciones día-estación), agregada a mes y año. Las estaciones se
describen además con atributos propios (tabla de estaciones).

| Atributo | Tipo de dato | Rol | Notas |
|----------|--------------|-----|-------|
| `indicativo` / `nombre` | categórico (nominal) | clave de estación | ~[n] niveles |
| `provincia` | categórico | agrupación | |
| `altitud` | cuantitativo (razón), secuencial | atributo de la estación | m |
| `fecha` | ordenado (secuencial, cíclico por mes) | clave temporal | diario → mes → año |
| `tmed`, `tmax`, `tmin` | cuantitativo (intervalo) | valor | °C; media mensual si ≥20 días válidos |
| `prec` | cuantitativo (razón) | valor | mm; suma mensual si ≥20 días válidos; «Ip» (inapreciable) = 0 |
| `velmedia`, `racha`, `sol` | cuantitativo | valor (cargados, no usados todavía) | |
| *derivados* | cuantitativo | valor | anomalía = valor − media mensual del periodo de referencia; tendencia (°C/década) = pendiente de regresión sobre medias anuales; perfil climático (12 Tª + 12 P) |

**Transformaciones:** agregación diario → mensual → anual (se exigen ≥20 días/mes y ≥10 meses/año),
cálculo de anomalías y tendencias, estandarización + PCA + k-means sobre el perfil climático de cada estación.

**Calidad de datos:** huecos de medición (NA), «Ip», decimales con coma, estaciones con series cortas
(filtradas con `--min-coverage`). [Describir qué se encontró en los datos reales.]

## 3. Abstracción de tareas

Siguiendo la tipología acción–objetivo vista en clase (analizar / buscar / consultar):

| ID | Tarea abstracta | Pregunta | Vista |
|----|-----------------|----------|-------|
| T1 | *Descubrir* y *identificar* **tendencias** en una serie temporal | Q1 | 1 · líneas |
| T2 | *Comparar* series de varias estaciones | Q1, Q5 | 1 · líneas |
| T3 | *Localizar* valores **extremos** (años/meses) | Q2 | 1 · líneas |
| T4 | *Identificar* **valores atípicos** en una matriz año × mes | Q2 | 2 · mapa de calor |
| T5 | *Descubrir* un **patrón estacional** en el cambio | Q2 | 2 · mapa de calor |
| T6 | *Descubrir* **correlación** entre dos atributos | Q3 | 3 · dispersión |
| T7 | *Identificar* **atípicos** entre estaciones | Q3 | 3 · dispersión |
| T8 | *Seleccionar* un **subconjunto** y propagarlo a otras vistas | Q5 | 3 y 4 → global |
| T9 | *Descubrir* **grupos** (clusters) | Q4 | 4 · PCA + k-means |
| T10 | *Resumir* y *comparar* las características de cada grupo | Q4 | 4 · líneas por grupo |

## Para completar entre todos
- [ ] Confirmar con el profesor/a que las preguntas son adecuadas (recomendado en el enunciado).
- [ ] Rellenar [periodo], [n] estaciones y los hallazgos sobre calidad con los datos reales.
- [ ] Decidir si se añaden velocidad del viento o sol (más tareas = más trabajo; el enunciado pide calidad, no cantidad).
