# ATLAS

**¿Sirve la tendencia para anticipar cuánta gente usará internet el año siguiente?** Lo medí en ocho países de América Latina con datos del Banco Mundial.

![Error de pronóstico por país: la tendencia de cinco años gana con claridad en Perú y Colombia, y pierde en Chile y México](docs/img/resultado.svg)

En conjunto sí, pero por poco: el error medio baja de 3,2 a 2,9 puntos porcentuales. En Colombia se reduce a la mitad. En Chile se duplica, porque su serie saltó en 2015 y luego se frenó: la recta proyectó un ritmo que ya no existía.

La lección útil es esa: un método que gana en promedio puede ser la peor opción para un país concreto.

## El explorador

![Explorador que compara el uso de internet en Colombia y Chile entre 2000 y 2024](docs/img/explorador.png)

**[Abrir el explorador](https://jefferson-ghb.github.io/atlas/)** para comparar países, cambiar el año de corte y revisar cada predicción una por una. También corre en local:

```bash
python web/construir.py
python -m http.server --directory _site
```

## Cómo está hecho

```mermaid
flowchart LR
    A[API del Banco Mundial] --> B[Validación<br>esquema, rango, huella]
    B --> C[Evaluación<br>ventana de 5 años]
    B --> D[dbt + DuckDB<br>5 modelos, 14 controles]
    C --> E[Explorador web]
    D --> E
```

- **Sin trampa temporal.** Cada predicción usa solo los cinco años anteriores al que intenta predecir.
- **Los faltantes se quedan faltantes.** No se rellenan ni se interpolan.
- **Si un control falla, no hay resultado.** El proceso se detiene antes de publicar.

Más detalle en el [estudio](research/README.md) y la [ingeniería](engineering/README.md).

## Reproducirlo

Con Python 3.13:

```bash
pip install -r engineering/requirements.txt
python -m unittest discover -s tests
python engineering/run_pipeline.py            # datos guardados
python engineering/run_pipeline.py --refresh  # consulta la API de nuevo
```

## Límites

- El Banco Mundial corrige cifras pasadas, y aquí se usa la versión corregida. En su momento, un analista no habría tenido exactamente estos datos.
- Son 64 predicciones en ocho países elegidos a propósito. No representan a toda la región.
- Describe tendencias; no explica sus causas.

## Datos y licencia

World Bank, *World Development Indicators*, [IT.NET.USER.ZS](https://data.worldbank.org/indicator/IT.NET.USER.ZS); fuente original: UIT. Licencia [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). El código tiene licencia [MIT](LICENSE).

Proyecto personal de [Jefferson Cuastusa](https://github.com/Jefferson-GHB), desarrollado con asistencia de IA.
