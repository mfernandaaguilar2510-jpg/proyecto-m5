# Adenda: Crimen y vigilancia en la Ciudad de México

30 de noviembre de 2026. Complementa `README.md` y `datos/README.md`.

## Antes de empezar

Descarga de nuevo el zip de crimen: los datos se corrigieron el 30 de noviembre. Si en tu carpeta `datos/` los archivos tienen la columna `alcaldia_catalogo`, es la versión anterior. Reemplaza solo los archivos de `datos/`; conserva tu spec, tu bitácora y tu análisis.

Después copia los tres archivos de esta adenda dentro de `datos/` y dile a tu agente: "Lee `datos/ADENDA.md`; si contradice a los README, vale la adenda".

## La pregunta

Los datos no dicen cuánta vigilancia hubo en cada colonia. Por eso puedes usar esta pregunta en lugar de la original:

> Si las patrullas se repartieran según los delitos denunciados en 2022 y 2023, ¿qué lugares habrían quedado con más o con menos vigilancia que la que sugieren las denuncias de 2024?

Si ya entregaste tu spec con la pregunta original, puedes conservarla si explicas este límite, o ajustar la spec antes de la clase del martes.

## Qué delitos usar

Trabaja con delitos que una patrulla podría prevenir. Como punto de partida, estas cuatro categorías de `categoria_delito`:

- ROBO A TRANSEUNTE EN VÍA PÚBLICA CON Y SIN VIOLENCIA
- ROBO DE VEHÍCULO CON Y SIN VIOLENCIA
- ROBO A REPARTIDOR CON Y SIN VIOLENCIA
- ROBO A NEGOCIO CON VIOLENCIA

Puedes cambiar la lista si lo justificas en tu spec.

## Datos nuevos

- `policia_por_zona.csv`: zona, turno, alcaldías, cuadrantes, vehículos y personal del Programa de Cuadrantes. Una fila por zona y turno (15 filas). Cuadrantes y vehículos se repiten en los tres turnos: no los sumes entre turnos. El personal sí cambia por turno.
- `zona_por_alcaldia.csv`: a qué zona pertenece cada alcaldía y cuántos cuadrantes tiene. Se une con tus datos por `alcaldia_hecho`. Los 847 cuadrantes suman lo mismo que en el archivo anterior.

Fuente: Secretaría de Seguridad Ciudadana de la Ciudad de México, "Programa de Cuadrantes - estructura y estado de fuerza inicial" y "Cuadrantes", Portal de Datos Abiertos de la CDMX (datos.cdmx.gob.mx), licencia CC BY 4.0. Descargados el 30 de noviembre de 2026. Los nombres de alcaldía se ajustaron para unirlos.

## El análisis, en tres partes

1. **Predecir.** Con 2022 y 2023, predice 2024 por colonia y alcaldía. Empieza con el promedio de los dos años: cualquier modelo más complejo debe ganarle.
2. **Asignar.** Reparte un número fijo de patrullas según tu predicción y compáralo con el reparto que habrías hecho conociendo 2024. Pregúntate cuánto del error es azar: aun con la tasa correcta, los conteos varían de un año a otro.
3. **Comparar por zona.** Compara la proporción del personal de cada zona con su proporción de delitos. Es descriptivo.

## Reto opcional: ¿y si una zona denuncia menos?

No es requisito ni da puntos adicionales. Es una simulación: el supuesto lo pones tú y hay que decirlo en la página.

1. Toma como referencia los conteos de 2022 y 2023 por colonia y alcaldía, y tu reparto de 1,000 patrullas.
2. Elige una zona. Supón que ahí cada delito denunciado se hubiera denunciado solo con probabilidad `d`. Para cada colonia de esa zona, sustituye el conteo por un sorteo binomial: `rng.binomial(conteo, d)`. Las demás zonas no cambian.
3. Vuelve a repartir las 1,000 patrullas con los conteos simulados. Los delitos de 2024 se quedan como están.
4. Repite 200 veces con semilla fija, para `d` igual a 1, 0.75, 0.5 y 0.25.
5. Reporta tres cosas: cuántas patrullas recibe la zona, cuántas de sus colonias quedan entre las 100 con más patrullas y qué porcentaje de los delitos de 2024 ocurre en esas 100 colonias.

Antes de correrla, escribe qué esperas. Después contesta: si solo miraras el porcentaje de delitos capturados en toda la ciudad, ¿notarías el problema? ¿Quién lo notaría?

Límites: la caída de patrullas de la zona es en parte aritmética, porque el reparto es proporcional. Además, las denuncias de 2024 tampoco son todos los delitos: la simulación muestra el mecanismo y no mide cuánto ocurre en la ciudad.

## Qué debe tener la página

Una figura o tabla con los lugares donde tu asignación se equivoca más, una figura que compare personal y delitos por zona, y una discusión de a quién perjudican los errores.

## Límites que debes discutir

- **El personal no tiene fecha.** Es el estado de fuerza inicial del programa; no se sabe si era igual de 2022 a 2024.
- **Comparar zonas no prueba una mala asignación.** Puede haber menos delitos porque hay más policía, o más policía porque había más delitos. ¿Qué dice el juego de inspección sobre esto?
- **Las denuncias no son todos los delitos.** Según la ENVIPE 2026 del INEGI, en la Ciudad de México en 93.7% de los delitos de 2025 no hubo denuncia o no se abrió carpeta. Si se denuncia distinto en cada lugar, tu modelo manda patrullas a donde más se denuncia.
- **Colonia faltante.** Algunas carpetas no traen colonia o alcaldía. Reporta cuántas pierdes.

## Para leer (opcional)

- Akpinar, De-Arteaga y Chouldechova (2021), "The effect of differential victim crime reporting on predictive policing systems": arxiv.org/abs/2102.00128
- Ensign, Friedler, Neville, Scheidegger y Venkatasubramanian (2018), "Runaway Feedback Loops in Predictive Policing": proceedings.mlr.press/v81/ensign18a.html

## Instalación en Windows (PowerShell)

```powershell
py -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

Dile a tu agente que use el Python de `.venv`.
