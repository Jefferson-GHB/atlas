# Ingeniería

`python engineering/run_pipeline.py` ejecuta, en orden:

1. Verifica la huella SHA-256 de la fuente y que el CSV coincida con ella.
2. Construye con dbt una vista y cuatro tablas en DuckDB.
3. Corre 14 controles de datos. Si uno falla, el proceso se detiene.
4. Escribe `build.json` con el linaje, los controles y la cobertura.

Con `--refresh` consulta primero la API del Banco Mundial. `atlas_dag.py` es una definición opcional para Airflow; no está desplegada.
