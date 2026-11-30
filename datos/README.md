# Datos: crimen en la Ciudad de México

Archivos: `carpetas_fgj_2022.csv`, `carpetas_fgj_2023.csv` y `carpetas_fgj_2024.csv`, uno por año del hecho. Una fila por carpeta de investigación (692,273 filas en total). Las tres tienen las mismas columnas y se apilan directamente.

Fuente: Fiscalía General de Justicia de la Ciudad de México, "Carpetas de investigación FGJ de la Ciudad de México", Portal de Datos Abiertos de la CDMX (datos.cdmx.gob.mx), licencia CC BY 4.0. Archivo acumulado descargado el 28 de noviembre de 2026; se conservaron los hechos ocurridos de 2022 a 2024.

Variables:
- `fecha_hecho`, `hora_hecho` (HH:MM): cuándo ocurrió el hecho.
- `delito`, `categoria_delito`.
- `colonia_catalogo`, `alcaldia_catalogo`.
- `latitud`, `longitud`, redondeadas a cinco decimales (faltan en cerca de 6% de las filas).

Son denuncias registradas, no delitos ocurridos: lo que no se denuncia no aparece. Tenlo presente al interpretar.
