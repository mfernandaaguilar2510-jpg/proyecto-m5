"""
Pone en sitio/index.html las cifras y la Tabla 1 que salen de analisis.py.
Asi ninguna cifra de la pagina se escribe a mano.

Correr despues de analisis.py:
    .venv/bin/python analisis/pagina.py

- Cada <span data-cifra="clave">...</span> de la pagina se rellena con el
  valor de esa clave en analisis/resultados/cifras.json.
- La Tabla 1 se escribe entre los comentarios "inicio tabla 1" y "fin tabla 1".
"""

import json
import re
from html import escape
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
RESULTADOS = RAIZ / "analisis" / "resultados"
PAGINA = RAIZ / "sitio" / "index.html"

N_COLONIAS = 10
# Con 1,000 patrullas casi todos los errores son -1, 0 o +1 patrulla, asi que
# hay muchos empates. Para ordenar la tabla se usa el error SIN redondear
# (la diferencia entre cuotas), que no empata. Ver la spec.
ORDENAR_POR = "error_sin_redondeo"

cifras = json.loads((RESULTADOS / "cifras.json").read_text(encoding="utf-8"))
cifras["pct_sin_lugar_vehiculo"] = cifras["pct_sin_lugar_por_categoria"][
    "ROBO DE VEHÍCULO CON Y SIN VIOLENCIA"
]


def formatear(valor):
    """1234 -> '1,234'; 12.1 -> '12.1'."""
    if isinstance(valor, float) and not valor.is_integer():
        return f"{valor:,.1f}"
    return f"{int(valor):,}"


html = PAGINA.read_text(encoding="utf-8")


# --- Cifras sueltas ---------------------------------------------------------
def reemplazar_cifra(m):
    clave = m.group(1)
    if clave not in cifras:
        raise KeyError(f"La pagina pide la cifra '{clave}', que no esta en cifras.json")
    return f'<span data-cifra="{clave}">{formatear(cifras[clave])}</span>'


html = re.sub(r'<span data-cifra="([^"]+)">[^<]*</span>', reemplazar_cifra, html)


# --- Tabla 1 ----------------------------------------------------------------
colonias = pd.read_csv(RESULTADOS / "colonias.csv")

faltante = colonias.nsmallest(N_COLONIAS, ORDENAR_POR)
sobrante = colonias.nlargest(N_COLONIAS, ORDENAR_POR)
ambas = colonias.loc[colonias[ORDENAR_POR].abs().nlargest(N_COLONIAS).index]


def tabla(df):
    filas = []
    for _, c in df.iterrows():
        filas.append(
            "<tr>"
            f"<td>{escape(c['colonia_catalogo'])}</td>"
            f"<td>{escape(c['alcaldia_hecho'].title())}</td>"
            f"<td class='num'>{c['prediccion_2024']:.1f}</td>"
            f"<td class='num'>{c['delitos_2024']}</td>"
            f"<td class='num'>{c['patrullas_asignadas']}</td>"
            f"<td class='num'>{c['patrullas_ideales']}</td>"
            f"<td class='num'>{c['error_sin_redondeo']:+.2f}</td>"
            "</tr>"
        )
    return (
        "<table>\n<thead><tr><th>Colonia</th><th>Alcaldía</th>"
        "<th class='num'>Robos predichos 2024</th><th class='num'>Robos 2024</th>"
        "<th class='num'>Patrullas asignadas</th><th class='num'>Patrullas ideales</th>"
        "<th class='num'>Error sin redondear</th></tr></thead>\n<tbody>\n"
        + "\n".join(filas)
        + "\n</tbody>\n</table>"
    )


bloque = f"""<!-- inicio tabla 1: la genera analisis/pagina.py, no editar a mano -->
    <div class="pestanas">
      <input type="radio" name="vista" id="ver-faltante" checked>
      <label for="ver-faltante">Les faltaron patrullas</label>
      <input type="radio" name="vista" id="ver-sobrante">
      <label for="ver-sobrante">Les sobraron patrullas</label>
      <input type="radio" name="vista" id="ver-ambas">
      <label for="ver-ambas">Ambas</label>
      <div class="vista vista-faltante">{tabla(faltante)}</div>
      <div class="vista vista-sobrante">{tabla(sobrante)}</div>
      <div class="vista vista-ambas">{tabla(ambas)}</div>
    </div>
    <p class="nota">Las {N_COLONIAS} colonias con mayor error. Error = patrullas asignadas con 2022–2023 menos patrullas ideales con 2024; negativo, faltaron; positivo, sobraron. Se ordena por el error sin redondear porque con 1,000 patrullas casi todos los errores enteros son de una patrulla y empatan.</p>
    <!-- fin tabla 1 -->"""

html, n = re.subn(
    r"<!-- inicio tabla 1.*?<!-- fin tabla 1 -->", lambda _: bloque, html, flags=re.S
)
assert n == 1, "No encontre los comentarios de la Tabla 1 en la pagina"

# --- Colonias por alcaldia (seccion de datos) -------------------------------
colonias["carpetas_2022_2024"] = colonias[["delitos_2022", "delitos_2023", "delitos_2024"]].sum(axis=1)
por_alcaldia = (
    colonias.groupby("alcaldia_hecho")
    .agg(colonias=("colonia_catalogo", "size"), carpetas=("carpetas_2022_2024", "sum"))
    .sort_values("carpetas", ascending=False)
)
filas = "\n".join(
    f"<tr><td>{escape(alcaldia.title())}</td>"
    f"<td class='num'>{fila['colonias']:,}</td><td class='num'>{fila['carpetas']:,}</td></tr>"
    for alcaldia, fila in por_alcaldia.iterrows()
)
bloque_alcaldias = f"""<!-- inicio colonias por alcaldia: la genera analisis/pagina.py, no editar a mano -->
        <details>
          <summary>Ver colonias y carpetas por alcaldía</summary>
          <table>
            <thead><tr><th>Alcaldía</th><th class='num'>Colonias</th><th class='num'>Carpetas de robo 2022–2024</th></tr></thead>
            <tbody>
{filas}
            </tbody>
            <tfoot><tr><th>Total</th><th class='num'>{por_alcaldia['colonias'].sum():,}</th><th class='num'>{por_alcaldia['carpetas'].sum():,}</th></tr></tfoot>
          </table>
        </details>
        <p class="nota">Colonias: todas las que aparecen en las bases con cualquier delito; algunas no tuvieron ninguno de los cuatro robos y entran con 0. Carpetas: robos de las cuatro categorías que quedan después de los filtros.</p>
        <!-- fin colonias por alcaldia -->"""
assert por_alcaldia["colonias"].sum() == cifras["colonias_universo"]
assert por_alcaldia["carpetas"].sum() == cifras["f4_final"]

html, n = re.subn(
    r"<!-- inicio colonias por alcaldia.*?<!-- fin colonias por alcaldia -->",
    lambda _: bloque_alcaldias,
    html,
    flags=re.S,
)
assert n == 1, "No encontre los comentarios de colonias por alcaldia en la pagina"

PAGINA.write_text(html, encoding="utf-8")
print("Pagina actualizada:", PAGINA)
