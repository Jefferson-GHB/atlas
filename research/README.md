# Estudio

Indicador `IT.NET.USER.ZS` del Banco Mundial (fuente original: UIT), licencia CC BY 4.0. Solo usa la biblioteca estándar de Python.

| Archivo | Qué es |
|---|---|
| `source.json` | Respuesta original de la API, sin tocar. Su SHA-256 queda en `atlas.json` |
| `observations.csv` | País, año y valor. Conserva los faltantes |
| `atlas.json` | Datos normalizados, pronósticos y métricas |

`python research/atlas.py` consulta la API y regenera los tres. El Banco Mundial revisa datos pasados, así que los resultados pueden cambiar.

**Evaluación.** Para cada año objetivo se entrena solo con los cinco años anteriores. Los dos métodos se comparan sobre los mismos casos: 8 países por 8 años (2017–2024). 2025 todavía no tiene dato.
