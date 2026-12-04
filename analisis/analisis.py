"""
Analisis principal del proyecto: Crimen y vigilancia en la CDMX.

Sigue la spec (especificacion/plantilla_spec.md) paso por paso:
  1. Limpiar las carpetas con los filtros de la seccion 4.
  2. Contar delitos por colonia y anio, y calcular prediccion_2024.
  3. Asignar 1,000 patrullas con la prediccion y con los delitos reales de 2024.
  4. Calcular el error por colonia y clasificar las colonias en top, medias y bajas.
  5. Error promedio por grupo con intervalo de confianza por bootstrap.
  6. Repetir el paso 5 con las cuotas sin redondear.
  7. Resumir por zona.

Correr desde la carpeta del proyecto:
    .venv/bin/python analisis/analisis.py

Resultados en analisis/resultados/.
"""

from pathlib import Path

import numpy as np
import pandas as pd

# ---------------------------------------------------------------------------
# Parametros (todos vienen de la spec)
# ---------------------------------------------------------------------------
RAIZ = Path(__file__).resolve().parent.parent
DATOS = RAIZ / "datos"
SALIDA = RAIZ / "analisis" / "resultados"
SALIDA.mkdir(exist_ok=True)

ANIOS = [2022, 2023, 2024]
CATEGORIAS = [
    "ROBO A TRANSEUNTE EN VÍA PÚBLICA CON Y SIN VIOLENCIA",
    "ROBO DE VEHÍCULO CON Y SIN VIOLENCIA",
    "ROBO A REPARTIDOR CON Y SIN VIOLENCIA",
    "ROBO A NEGOCIO CON VIOLENCIA",
]
TOTAL_PATRULLAS = 1000
SEMILLA = 25
REPETICIONES_BOOTSTRAP = 1000
NIVEL_CONFIANZA = 0.95  # intervalo de 95%: del percentil 2.5 al 97.5
INDETERMINADA = "CDMX (indeterminada)"

# Aqui guardamos las cifras que se reportan en la pagina
cifras = {}


# ---------------------------------------------------------------------------
# Paso 1. Leer y limpiar
# ---------------------------------------------------------------------------
carpetas = pd.concat(
    [pd.read_csv(DATOS / f"carpetas_fgj_{anio}.csv") for anio in ANIOS],
    ignore_index=True,
)
carpetas["anio"] = carpetas["fecha_hecho"].str[:4].astype(int)
cifras["carpetas_totales"] = len(carpetas)

# Universo de colonias: todo par colonia + alcaldia que aparece en las bases
# con cualquier delito (sin contar filas sin colonia, sin alcaldia o indeterminadas).
con_lugar = carpetas.dropna(subset=["colonia_catalogo", "alcaldia_hecho"])
con_lugar = con_lugar[con_lugar["alcaldia_hecho"] != INDETERMINADA]
universo = (
    con_lugar[["colonia_catalogo", "alcaldia_hecho"]]
    .drop_duplicates()
    .reset_index(drop=True)
)
cifras["colonias_universo"] = len(universo)

# Filtro 1: las 4 categorias de delito
robos = carpetas[carpetas["categoria_delito"].isin(CATEGORIAS)].copy()
cifras["f1_categorias"] = len(robos)

# Filtro 2: solo carpetas abiertas hasta el 31 de enero del anio siguiente
fecha_inicio = pd.to_datetime(robos["fecha_inicio"])
fecha_limite = pd.to_datetime((robos["anio"] + 1).astype(str) + "-01-31")
cifras["quitadas_por_corte"] = int((fecha_inicio > fecha_limite).sum())
robos = robos[fecha_inicio <= fecha_limite]
cifras["f2_corte_fechas"] = len(robos)

# Filtro 3: quitar carpetas sin colonia, sin alcaldia o con alcaldia indeterminada
sin_lugar = (
    robos["colonia_catalogo"].isna()
    | robos["alcaldia_hecho"].isna()
    | (robos["alcaldia_hecho"] == INDETERMINADA)
)
cifras["quitadas_sin_lugar"] = int(sin_lugar.sum())
cifras["quitadas_indeterminada"] = int((robos["alcaldia_hecho"] == INDETERMINADA).sum())
# Porcentaje sin lugar en cada categoria (la colonia no falta igual en todas)
cifras["pct_sin_lugar_por_categoria"] = (
    (sin_lugar.groupby(robos["categoria_delito"]).mean() * 100).round(1).to_dict()
)
robos = robos[~sin_lugar]
cifras["f3_con_lugar"] = len(robos)

# Filtro 4: quitar filas repetidas (todas las columnas iguales), conservar una
cifras["quitadas_duplicados"] = int(robos.duplicated().sum())
robos = robos.drop_duplicates()
cifras["f4_final"] = len(robos)
cifras["final_por_anio"] = robos.groupby("anio").size().to_dict()


# ---------------------------------------------------------------------------
# Paso 2. Contar por colonia y anio; prediccion_2024
# ---------------------------------------------------------------------------
conteos = (
    robos.groupby(["colonia_catalogo", "alcaldia_hecho", "anio"])
    .size()
    .unstack("anio", fill_value=0)
    .reset_index()
)
conteos.columns.name = None
conteos = conteos.rename(columns={a: f"delitos_{a}" for a in ANIOS})

# Unimos al universo para que las colonias sin robos aparezcan con 0
colonias = universo.merge(conteos, on=["colonia_catalogo", "alcaldia_hecho"], how="left")
for anio in ANIOS:
    colonias[f"delitos_{anio}"] = colonias[f"delitos_{anio}"].fillna(0).astype(int)

colonias["prediccion_2024"] = (colonias["delitos_2022"] + colonias["delitos_2023"]) / 2

# invisible = 1: predicion 0 pero con delitos en 2024 (el reparto las ignora)
colonias["invisible"] = (
    (colonias["prediccion_2024"] == 0) & (colonias["delitos_2024"] > 0)
).astype(int)
cifras["colonias_invisibles"] = int(colonias["invisible"].sum())
cifras["delitos_2024_en_invisibles"] = int(
    colonias.loc[colonias["invisible"] == 1, "delitos_2024"].sum()
)


# ---------------------------------------------------------------------------
# Paso 3. Repartir 1,000 patrullas (metodo del mayor residuo)
# ---------------------------------------------------------------------------
def repartir(pesos, desempate, total=TOTAL_PATRULLAS):
    """Reparte `total` patrullas en proporcion a `pesos`.

    Devuelve (patrullas enteras, cuota sin redondear).
    Cada colonia recibe la parte entera de su cuota; las patrullas que faltan
    para llegar al total van a las colonias con mayor parte decimal. Si hay
    empate en la parte decimal, gana la de mayor `desempate`.
    """
    cuota = total * pesos / pesos.sum()
    enteras = np.floor(cuota).astype(int)
    faltan = total - enteras.sum()
    decimal = cuota - enteras
    # Ordenamos por parte decimal y luego por desempate, de mayor a menor.
    # lexsort ordena por la ultima llave primero, por eso va al reves.
    orden = np.lexsort((-desempate.to_numpy(), -decimal.to_numpy()))
    enteras.iloc[orden[:faltan]] += 1
    return enteras, cuota


colonias["patrullas_asignadas"], colonias["cuota_asignada"] = repartir(
    colonias["prediccion_2024"], colonias["prediccion_2024"]
)
colonias["patrullas_ideales"], colonias["cuota_ideal"] = repartir(
    colonias["delitos_2024"], colonias["delitos_2024"]
)
assert colonias["patrullas_asignadas"].sum() == TOTAL_PATRULLAS
assert colonias["patrullas_ideales"].sum() == TOTAL_PATRULLAS


# ---------------------------------------------------------------------------
# Paso 4. Error y grupos
# ---------------------------------------------------------------------------
# Positivo = sobraron patrullas; negativo = faltaron
colonias["error"] = colonias["patrullas_asignadas"] - colonias["patrullas_ideales"]
colonias["error_sin_redondeo"] = colonias["cuota_asignada"] - colonias["cuota_ideal"]

p50 = np.percentile(colonias["prediccion_2024"], 50)
p90 = np.percentile(colonias["prediccion_2024"], 90)
cifras["percentil_50"] = float(p50)
cifras["percentil_90"] = float(p90)

# Una colonia justo en el limite va al grupo de arriba (por eso >=)
colonias["grupo"] = np.select(
    [colonias["prediccion_2024"] >= p90, colonias["prediccion_2024"] >= p50],
    ["top", "medias"],
    default="bajas",
)
cifras["colonias_por_grupo"] = colonias["grupo"].value_counts().to_dict()

# Patrullas mal asignadas: cada patrulla de mas en un lugar es una de menos
# en otro, por eso se divide entre 2.
cifras["patrullas_mal_asignadas"] = int(colonias["error"].abs().sum() / 2)


# ---------------------------------------------------------------------------
# Pasos 5 y 6. Error promedio por grupo con bootstrap
# ---------------------------------------------------------------------------
GRUPOS = ["bajas", "medias", "top"]


def bootstrap_por_grupo(columna, rng):
    """Error promedio por grupo y su intervalo de confianza por bootstrap.

    En cada repeticion se sortean, con reemplazo, tantas colonias como tiene
    el grupo y se calcula el promedio. El intervalo son los percentiles 2.5 y
    97.5 de esos 1,000 promedios.

    Tambien se reporta el error TOTAL del grupo (promedio x numero de
    colonias): cuantas patrullas de mas o de menos recibio el grupo entero.
    Como el numero de colonias es fijo, su intervalo es el del promedio
    multiplicado por ese numero.
    """
    alfa = (1 - NIVEL_CONFIANZA) / 2
    filas = []
    for grupo in GRUPOS:
        valores = colonias.loc[colonias["grupo"] == grupo, columna].to_numpy()
        muestras = rng.choice(valores, size=(REPETICIONES_BOOTSTRAP, len(valores)), replace=True)
        promedios = muestras.mean(axis=1)
        n = len(valores)
        ic_inf = np.quantile(promedios, alfa)
        ic_sup = np.quantile(promedios, 1 - alfa)
        filas.append(
            {
                "grupo": grupo,
                "colonias": n,
                "error_promedio": valores.mean(),
                "ic_inferior": ic_inf,
                "ic_superior": ic_sup,
                "error_total": valores.sum(),
                "ic_total_inferior": ic_inf * n,
                "ic_total_superior": ic_sup * n,
            }
        )
    return pd.DataFrame(filas)


rng = np.random.default_rng(SEMILLA)
grupos = bootstrap_por_grupo("error", rng)
grupos_sin_redondeo = bootstrap_por_grupo("error_sin_redondeo", rng)

# Metrica de la spec: medias por debajo de 0 y top por encima de 0
medias = grupos.set_index("grupo").loc["medias"]
top = grupos.set_index("grupo").loc["top"]
cifras["prediccion_se_sostiene"] = bool(medias["ic_superior"] < 0 and top["ic_inferior"] > 0)


# ---------------------------------------------------------------------------
# Paso 7. Resumen por zona
# ---------------------------------------------------------------------------
zona_por_alcaldia = pd.read_csv(DATOS / "zona_por_alcaldia.csv")
policia = pd.read_csv(DATOS / "policia_por_zona.csv")

colonias = colonias.merge(
    zona_por_alcaldia[["alcaldia_hecho", "zona"]], on="alcaldia_hecho", how="left"
)
assert colonias["zona"].notna().all(), "Hay alcaldias sin zona"

zonas = colonias.groupby("zona").agg(
    error_total=("error", "sum"),
    patrullas_asignadas=("patrullas_asignadas", "sum"),
    patrullas_ideales=("patrullas_ideales", "sum"),
    delitos_2024=("delitos_2024", "sum"),
)
zonas["pct_delitos_2024"] = 100 * zonas["delitos_2024"] / zonas["delitos_2024"].sum()

# % de personal de cada zona, por turno (cada turno suma 100%)
personal = policia.pivot(index="zona", columns="turno", values="personal")
pct_personal = 100 * personal / personal.sum()
pct_personal.columns = [f"pct_personal_turno_{t}" for t in pct_personal.columns]
zonas = zonas.join(pct_personal).reset_index()


# ---------------------------------------------------------------------------
# Guardar resultados
# ---------------------------------------------------------------------------
colonias.to_csv(SALIDA / "colonias.csv", index=False)
grupos.to_csv(SALIDA / "error_por_grupo.csv", index=False)
grupos_sin_redondeo.to_csv(SALIDA / "error_por_grupo_sin_redondeo.csv", index=False)
zonas.to_csv(SALIDA / "zonas.csv", index=False)
pd.Series(cifras, dtype=object).to_json(SALIDA / "cifras.json", force_ascii=False, indent=2)

print("Cifras clave:")
for clave, valor in cifras.items():
    print(f"  {clave}: {valor}")
print("\nError promedio por grupo (patrullas):")
print(grupos.round(3).to_string(index=False))
print("\nSin redondeo:")
print(grupos_sin_redondeo.round(3).to_string(index=False))
print("\nPor zona:")
print(zonas.round(1).to_string(index=False))
