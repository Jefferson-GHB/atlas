"""Genera docs/img/resultado.svg desde research/atlas.json."""
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
d = json.loads((RAIZ / "research/atlas.json").read_text(encoding="utf-8"))
filas = []
for cod, pais in d["countries"].items():
    f = [x for x in d["folds"] if x["country"] == cod]
    mae = lambda m: sum(abs(x[m] - x["actual"]) for x in f) / len(f)
    filas.append((pais, mae("baseline"), mae("linear")))
filas.sort(key=lambda r: r[2] - r[1])
num = lambda v: f"{v:.1f}".replace(".", ",")
X0, X1, MAXIMO, Y0, PASO = 250, 1010, 6, 176, 46
x = lambda v: X0 + v * (X1 - X0) / MAXIMO
alto = Y0 + PASO * len(filas) + 34
fin = Y0 + PASO * (len(filas) - 1) + 22
s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 {alto}" role="img" aria-label="Error de pronóstico por país: repetir el último dato frente a una tendencia de cinco años">',
     '<style>text{font-family:-apple-system,"Segoe UI",Inter,Helvetica,Arial,sans-serif}.t{fill:#F2F7FB}.m{fill:#A2B4CC}</style>',
     f'<rect width="1100" height="{alto}" rx="18" fill="#111E30"/>',
     '<text class="t" x="44" y="58" font-size="28" font-weight="700">La tendencia mejora el pronóstico en cinco de ocho países</text>',
     '<text class="m" x="44" y="90" font-size="18">Error medio al predecir el uso de internet del año siguiente, 2017–2024, en puntos porcentuales</text>',
     '<circle cx="52" cy="124" r="7" fill="#8593A8"/><text class="m" x="68" y="130" font-size="17">Repetir el último dato</text>',
     '<circle cx="272" cy="124" r="7" fill="#16A394"/><text class="m" x="288" y="130" font-size="17">Tendencia de cinco años</text>']
for v in range(0, MAXIMO + 1, 2):
    s.append(f'<line x1="{x(v):.0f}" x2="{x(v):.0f}" y1="{Y0-24}" y2="{fin}" stroke="#2A3B54"/><text class="m" x="{x(v):.0f}" y="{fin+24}" font-size="15" text-anchor="middle">{v}</text>')
for i, (pais, b, l) in enumerate(filas):
    y = Y0 + i * PASO
    izq, der = (l, b) if l < b else (b, l)
    cerca = der - izq < .35
    s.append(f'<text class="t" x="{X0-24}" y="{y+6}" font-size="19" text-anchor="end">{pais}</text>'
             f'<line x1="{x(b):.1f}" x2="{x(l):.1f}" y1="{y}" y2="{y}" stroke="#4A5E7A" stroke-width="3"/>'
             f'<circle cx="{x(b):.1f}" cy="{y}" r="8" fill="#8593A8" stroke="#111E30" stroke-width="2"/>'
             f'<circle cx="{x(l):.1f}" cy="{y}" r="8" fill="#16A394" stroke="#111E30" stroke-width="2"/>'
             f'<text class="t" x="{x(izq)-16:.1f}" y="{y+6}" font-size="16" text-anchor="end">{num(izq)}</text>'
             f'<text class="t" x="{x(der)+16:.1f}" y="{y+6}" font-size="16">{num(der)}</text>')
s.append("</svg>")
(RAIZ / "docs/img/resultado.svg").write_text("\n".join(s), encoding="utf-8")
print([(p, round(b, 2), round(l, 2)) for p, b, l in filas])
