"""Arma el sitio estatico en _site/ a partir de web/ y de los resultados."""
import shutil
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DESTINO = RAIZ / "_site"

if DESTINO.exists():
    shutil.rmtree(DESTINO)
shutil.copytree(RAIZ / "web", DESTINO, ignore=shutil.ignore_patterns("*.py", "__pycache__"))
(DESTINO / "datos").mkdir()
for origen in ("research/atlas.json", "research/observations.csv", "engineering/build.json"):
    shutil.copy(RAIZ / origen, DESTINO / "datos")
print("Sitio listo en", DESTINO)
