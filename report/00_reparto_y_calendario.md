# Reparto del trabajo y calendario (entrega: 11 de enero de 2027)

## Roles (grupo de 5 → mínimo 4 idioms; aquí hay 4 vistas + vistas coordinadas + clustering)

| Persona | Código | Informe | Revisa el código de |
|---------|--------|---------|---------------------|
| 1 · Datos e integración | `scripts/*`, `modules/data.py`, `modules/state.py`, `app.py`, despliegue | Abstracción de datos, instrucciones de uso y ejecución local, URL | 5 |
| 2 · Evolución temporal | `modules/timeline.py` | Tareas T1–T3, codificación e interacción vista 1 | 1 |
| 3 · Anomalías | `modules/anomalies.py` | Tareas T4–T5, vista 2 (paleta divergente) | 2 |
| 4 · Altitud y tendencia | `modules/relations.py`, `modules/selection.py` | Tareas T6–T8, vista 3 | 3 |
| 5 · Clustering y calidad | `modules/clusters.py`, `report/03_uso_de_ia.md`, pruebas finales | Tareas T9–T10, vista 4, declaración de IA | 4 |

Todos: capturas de pantalla de su vista contestando una pregunta del analista, y relectura cruzada del informe.

## Esta semana (12–18 dic)
- [ ] **Todos:** clonar el repo, crear el entorno y arrancar la app con datos de demo (`README.md`).
- [ ] **P1:** crear el repositorio en GitHub y dar acceso al grupo; pedir la API key de AEMET.
- [ ] **P1:** lanzar `scripts/download_aemet.py` (primero la prueba con `--max-stations 5`, luego la completa).
- [ ] **P1:** desplegar la app de demo en shinyapps.io o Posit Connect Cloud (`deploy/DEPLOY.md`) para descubrir
      los problemas de despliegue ya.
- [ ] **Todos (sesión de 1–2 h):** revisar y cerrar `report/01_problema_datos_tareas.md` (preguntas y tareas).
- [ ] **Grupo:** escribir al profesor (pablo.toharia@upm.es) confirmando el dataset aprobado y, si se quiere,
      las preguntas del analista. El plazo de aprobación del dataset (5 oct) ya pasó: recordadle cuál era.

## Calendario
| Fechas | Hito |
|--------|------|
| 12–18 dic | Repo, datos reales descargados, despliegue de prueba, tareas y abstracciones cerradas |
| 19–28 dic | Cada persona mejora su vista con **datos reales** (ajustar paletas, rangos, límites); Navidad: nada crítico aquí |
| 29 dic–4 ene | Integración, vistas coordinadas, pulido de interacción, decidir extras |
| 5–8 ene | Despliegue final, capturas, informe completo, revisión cruzada |
| 9–10 ene | Pruebas con la URL pública, empaquetar `.zip` (código + PDF), margen |
| **11 ene** | **Entrega en Moodle** (solo un miembro) |

## Checklist final del enunciado
- [ ] ≥ 4 idioms (grupo de 5), cada uno con ≥ 1 interacción significativa
- [ ] Publicada online (shinyapps.io / Posit Connect Cloud) y URL en el informe
- [ ] Informe PDF estructurado en los 4 niveles, con capturas, instrucciones de acceso/uso y de ejecución local
- [ ] Declaración de uso de IA en el informe
- [ ] Todo en un único `.zip` (código + PDF); no incluir `.env` ni la API key
- [ ] Extras justificados: vistas coordinadas ✔, clustering ✔; mapa solo si una tarea lo justifica
