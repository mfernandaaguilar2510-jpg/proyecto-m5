# Datos: crimen en la Ciudad de México

Archivos: `carpetas_fgj_2022.csv`, `carpetas_fgj_2023.csv` y `carpetas_fgj_2024.csv`, uno por año del hecho. Una fila por carpeta de investigación (692,273 filas en total). Las tres tienen las mismas columnas y se apilan directamente.

Fuente: Fiscalía General de Justicia de la Ciudad de México, "Carpetas de investigación FGJ de la Ciudad de México", Portal de Datos Abiertos de la CDMX (datos.cdmx.gob.mx), licencia CC BY 4.0. Archivo acumulado descargado el 28 de noviembre de 2026; se conservaron los hechos ocurridos de 2022 a 2024.

Variables:
- `fecha_hecho` (AAAA-MM-DD), `hora_hecho` (HH:MM): cuándo ocurrió el hecho.
- `fecha_inicio` (AAAA-MM-DD): cuándo se abrió la carpeta.
- `delito`, `categoria_delito`.
- `colonia_catalogo`: colonia, falta en cerca de 7% de las filas. `alcaldia_hecho`: alcaldía, falta en 1.5% y otro 2.3% dice "CDMX (indeterminada)".
- `latitud`, `longitud`, redondeadas a cinco decimales (faltan en cerca de 6% de las filas).

Son denuncias registradas, no delitos ocurridos: lo que no se denuncia no aparece. Tenlo presente al interpretar.

Antes de analizar:
- **Usa colonia y alcaldía juntas.** 88 nombres de colonia aparecen en más de una alcaldía; si agrupas solo por nombre, mezclas lugares distintos.
- **2024 está incompleto.** El archivo incluye carpetas abiertas hasta el 31 de enero de 2025, así que faltan las denuncias tardías de 2024. Para comparar años, conserva en cada uno solo las carpetas abiertas hasta el 31 de enero del año siguiente.
- **Elige qué delitos dependen de una patrulla** y justifícalo en tu spec. El archivo incluye fraude, violencia familiar y "HECHO NO DELICTIVO".
- **Hay 3,050 filas que repiten todos los valores de otra.** No hay número de carpeta para saber si son el mismo hecho. No las borres sin explicarlo.
- **La hora es aproximada.** 8.9% de las carpetas dice 12:00 y casi la mitad cae en el minuto 00.
- **La colonia falta más en algunos delitos**: 56% en lesiones por disparo y 26% en violación. Al agrupar por colonia, esas carpetas se pierden.
- **No hay datos de patrullas.** Puedes simular a dónde las mandaría tu modelo y dónde fallaría, no medir la vigilancia real.
- **Publica por colonia y alcaldía, sin mapas de puntos.** Hay delitos sexuales y violencia familiar con coordenadas precisas.

Versión corregida del 30 de noviembre de 2026: se reemplazó `alcaldia_catalogo`, que no traía la alcaldía, por `alcaldia_hecho`; se unificó el formato de `fecha_hecho` y se agregó `fecha_inicio`.
