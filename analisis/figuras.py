"""
Figuras de la pagina. Lee los resultados de analisis/analisis.py.

Correr despues de analisis.py:
    .venv/bin/python analisis/figuras.py

Guarda las figuras en sitio/figuras/.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # dibujar sin abrir ventanas
import matplotlib.pyplot as plt
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
RESULTADOS = RAIZ / "analisis" / "resultados"
FIGURAS = RAIZ / "sitio" / "figuras"
FIGURAS.mkdir(exist_ok=True)

# ---------------------------------------------------------------------------
# TITULOS: escribelos tu con el hallazgo de cada figura.
# ---------------------------------------------------------------------------
TITULO_FIGURA_1 = "Patrullas de más o de menos por grupo de colonias"
TITULO_FIGURA_2 = "Personal policial y robos denunciados por zona"

# Colores (paleta validada para daltonismo) y estilo sobrio
AZUL = "#257de0"
NARANJA = "#f47230"
AZULES_TURNO = ["#84b9f3", "#257de0", "#0f4a96"]  # turno 1, 2 y 3: claro a oscuro
TEXTO = "#191919"
TEXTO_SECUNDARIO = "#666666"
REJILLA = "#e5e5e5"

plt.rcParams.update(
    {
        "font.family": "Helvetica",
        "font.size": 11,
        "axes.edgecolor": REJILLA,
        "axes.labelcolor": TEXTO_SECUNDARIO,
        "xtick.color": TEXTO_SECUNDARIO,
        "ytick.color": TEXTO_SECUNDARIO,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "axes.grid.axis": "y",
        "grid.color": REJILLA,
        "grid.linewidth": 1,
        "figure.dpi": 100,
        "savefig.dpi": 200,
        "savefig.bbox": "tight",
    }
)

NOMBRES_GRUPO = {
    "bajas": "Bajas\n(< percentil 50)",
    "medias": "Medias\n(percentil 50 a 90)",
    "top": "Top\n(percentil 90 o más)",
}


# ---------------------------------------------------------------------------
# Figura 1: error total por grupo (patrullas de mas o de menos), con y sin redondeo
# ---------------------------------------------------------------------------
con = pd.read_csv(RESULTADOS / "error_por_grupo.csv")
sin = pd.read_csv(RESULTADOS / "error_por_grupo_sin_redondeo.csv")

fig, ax = plt.subplots(figsize=(8, 5))
posiciones = range(len(con))
desplazamiento = 0.12  # separa las dos series para que no se encimen

for datos, color, etiqueta, dx in [
    (con, AZUL, "Patrullas enteras (redondeadas)", -desplazamiento),
    (sin, NARANJA, "Cuotas sin redondear", desplazamiento),
]:
    x = [p + dx for p in posiciones]
    ax.errorbar(
        x,
        datos["error_total"],
        yerr=[
            datos["error_total"] - datos["ic_total_inferior"],
            datos["ic_total_superior"] - datos["error_total"],
        ],
        fmt="o",
        color=color,
        markersize=8,
        markeredgecolor="white",
        markeredgewidth=2,
        elinewidth=2,
        capsize=0,
        label=etiqueta,
        zorder=3,
    )
    # Valor junto al punto azul (el principal); el naranja queda en la leyenda
    if color == AZUL:
        for xi, yi in zip(x, datos["error_total"]):
            ax.annotate(f"{yi:+.0f}".replace("-", "−"), (xi, yi), xytext=(-10, 0), textcoords="offset points",
                        ha="right", va="center", fontsize=10, color=TEXTO)

ax.axhline(0, color=TEXTO_SECUNDARIO, linewidth=1, zorder=2)
ax.set_xticks(list(posiciones))
ax.set_xticklabels([f"{NOMBRES_GRUPO[g]}\n{n:,} colonias" for g, n in zip(con["grupo"], con["colonias"])])
ax.set_xlabel("Grupo de colonias según su predicción para 2024")
ax.set_ylabel("Patrullas de más (+) o de menos (−)\nen el grupo, de 1,000 repartidas")
ax.set_title(TITULO_FIGURA_1, loc="left", fontsize=13, color=TEXTO, pad=28)
ax.text(
    0, 1.02,
    "Punto = suma del error de las colonias del grupo; línea = intervalo de confianza de 95% (bootstrap)",
    transform=ax.transAxes, fontsize=9, color=TEXTO_SECUNDARIO,
)
ax.legend(frameon=False, loc="upper left")
ax.grid(axis="x", visible=False)
fig.savefig(FIGURAS / "error_por_grupo.png")
plt.close(fig)


# ---------------------------------------------------------------------------
# Figura 2: % de personal (por turno) y % de robos de 2024, por zona
# ---------------------------------------------------------------------------
zonas = pd.read_csv(RESULTADOS / "zonas.csv").sort_values("pct_delitos_2024", ascending=False)

series = [
    ("pct_personal_turno_1", AZULES_TURNO[0], "Personal, turno 1"),
    ("pct_personal_turno_2", AZULES_TURNO[1], "Personal, turno 2"),
    ("pct_personal_turno_3", AZULES_TURNO[2], "Personal, turno 3"),
    ("pct_delitos_2024", NARANJA, "Robos denunciados en 2024"),
]
ancho = 0.19
fig, ax = plt.subplots(figsize=(9, 5))
for i, (columna, color, etiqueta) in enumerate(series):
    x = [z + (i - 1.5) * (ancho + 0.01) for z in range(len(zonas))]
    barras = ax.bar(x, zonas[columna], width=ancho, color=color, label=etiqueta, zorder=3)
    if columna == "pct_delitos_2024":
        ax.bar_label(barras, fmt="%.0f%%", padding=2, fontsize=9, color=TEXTO)

ax.set_xticks(range(len(zonas)))
ax.set_xticklabels(zonas["zona"])
ax.set_xlabel("Zona del Programa de Cuadrantes")
ax.set_ylabel("Porcentaje del total de la ciudad (%)")
ax.set_title(TITULO_FIGURA_2, loc="left", fontsize=13, color=TEXTO, pad=28)
ax.text(
    0, 1.02,
    "Cada color suma 100% entre las cinco zonas. Zonas ordenadas por robos denunciados.",
    transform=ax.transAxes, fontsize=9, color=TEXTO_SECUNDARIO,
)
ax.legend(frameon=False, ncol=2, loc="upper right")
ax.set_ylim(0, zonas[[s[0] for s in series]].max().max() * 1.25)
fig.savefig(FIGURAS / "personal_vs_robos_por_zona.png")
plt.close(fig)

print("Figuras guardadas en", FIGURAS)
