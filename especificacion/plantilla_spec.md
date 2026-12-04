# Especificación del proyecto

**Nombre:** Maria Fernanda Aguilar Reyes  
**Fecha:** 30 de noviembre de 2026

## 1. Pregunta

Si 1,000 patrullas se repartieran entre las colonias de la CDMX según los delitos denunciados en 2022 y 2023, ¿qué colonias habrían recibido más o menos patrullas de las que sugieren las denuncias de 2024? Predigo y asigno por colonia, y resumo los resultados por zona.

## 2. Modelo del Módulo 1

Uso el juego de inspección con dos jugadores:

- **Policía (inspector):** decide si vigila una zona. Aquí sigue una regla fija: reparte patrullas según las denuncias de 2022–2023.
- **Infractor (inspeccionado):** decide si comete un delito y en qué zona. Puede intuir dónde suele estar la policía.

**Pagos:**

- **Infractor:** gana g si delinque y no hay vigilancia; pierde p (el castigo) si lo atrapan; 0 si no delinque.
- **Policía:** paga c (costo de patrullar) cada vez que vigila; sufre L (daño del delito) si hay delito y no vigiló; 0 si no vigila y no hay delito.

g, p, c y L son símbolos del modelo; mis datos no los miden.

**Equilibrio.** No hay equilibrio en estrategias puras, solo uno mixto. Cada probabilidad sale de dejar indiferente al otro jugador:

- El infractor es indiferente si q(−p) + (1−q)g = 0, así que q* = g / (g + p). La probabilidad de vigilar depende de los pagos del infractor.
- La policía es indiferente si −c = −rL, así que r* = c / L. La probabilidad de delinquir depende de los pagos de la policía.

**Consecuencia:** en este juego, subir el castigo p no baja el delito; solo reduce cuánto hay que vigilar.

### ¿Por qué es un problema público?

- **Se puede explotar:** el equilibrio pide vigilancia aleatoria. Si la policía siempre va a los mismos lugares, el infractor sabe dónde no habrá patrulla.
- **Llega tarde:** repartir con 2022–2023 es vigilar el delito de antes. Si el delito se movió, en 2024 habrá colonias con patrullas de más y otras con patrullas de menos.
- **Se refuerza solo:** donde hay más policía se registran más denuncias, y esas denuncias atraen más policía.
- **Reparte mal un recurso público:** el costo lo pagan quienes viven en las colonias con menos vigilancia de la que necesitan.

## 3. Predicción

Divido las colonias en tres grupos según su prediccion_2024 (supuesto mío): top (percentil 90 o más), medias (del percentil 50 hasta antes del percentil 90) y bajas (menos del percentil 50). Si una colonia cae justo en el límite entre dos grupos, va al grupo de arriba.

Si la vigilancia predecible desplaza el delito, espero que:

- En las colonias top, el error promedio sea positivo (les sobraron patrullas: tenían más denuncias antes que en 2024).
- En las colonias medias, el error promedio sea negativo (les faltaron patrullas: sus denuncias crecieron en 2024).

La predicción es falsa si el error promedio de las colonias medias es cero o positivo, o si no hay diferencia entre el error de las colonias top y el de las medias.

Hablo de denuncias, no de inseguridad real, y de un patrón consistente con desplazamiento: no puedo probar la causa porque no hay datos de patrullaje.

## 4. Datos y variables

| Archivo | Columnas | Para qué |
|---|---|---|
| `datos/carpetas_fgj_2022.csv, _2023, _2024` | fecha_hecho, fecha_inicio, categoria_delito, colonia_catalogo, alcaldia_hecho | Contar delitos por colonia y año |
| `datos/zona_por_alcaldia.csv` | alcaldia_hecho, zona | Pasar de alcaldía a zona |
| `datos/policia_por_zona.csv` | zona, turno, personal | Comparar personal contra delitos por zona |

**Filtros:**

- `categoria_delito` en: robo a transeúnte en vía pública con y sin violencia, robo de vehículo con y sin violencia, robo a repartidor con y sin violencia, robo a negocio con violencia. Elijo estos porque ocurren en la calle y pueden aumentar o disminuir con la presencia policial.
- Solo carpetas con fecha_inicio ≤ 31 de enero del año siguiente al de fecha_hecho, para que los tres años tengan el mismo tiempo de denuncia.
- Quito las 3,627 carpetas sin colonia o sin alcaldía, porque no se pueden asignar a ninguna unidad. Reporto cuántas se pierden. También quito las que dicen "CDMX (indeterminada)" en alcaldia_hecho, porque no dicen en qué alcaldía ocurrió el delito (en mis 4 categorías, después del corte de fechas, son 455 y ninguna trae colonia, así que ya están dentro de las 3,627).
- Quito los 10 duplicados y conservo un solo registro de cada uno.

**Variables:**

- **Colonia (unidad):** el par colonia_catalogo + alcaldia_hecho, porque hay colonias con el mismo nombre en distintas alcaldías. Incluyo todas las colonias que aparecen en las bases con cualquier delito; las que no tuvieron ninguno de mis 4 robos entran con 0.
- **Año:** año de fecha_hecho.
- **Delitos por colonia y año:** total de carpetas de las 4 categorías juntas.
- **prediccion_2024:** promedio de los delitos de 2022 y 2023. Las 42 colonias con 0 en ese periodo y delitos en 2024 conservan predicción 0 (no reciben patrullas) y las marco como invisible = 1.
- **patrullas_asignadas:** cuota = 1,000 × (predicción de la colonia / suma de predicciones). Redondeo por mayor residuo: cada colonia recibe la parte entera de su cuota y las patrullas que faltan para llegar a 1,000 van a las colonias con mayor parte decimal (en empate, a la de mayor predicción). Guardo también la cuota sin redondear.
- **patrullas_ideales:** el mismo reparto y redondeo, con los delitos de 2024.
- **error:** asignadas − ideales, en número de patrullas. Positivo = sobraron patrullas; negativo = faltaron.
- **Zona:** se une alcaldia_hecho con zona_por_alcaldia.csv (nombres normalizados).
- **% de personal por zona:** personal de la zona / personal total, calculado para cada turno (1, 2 y 3).
- **% de delitos por zona:** delitos 2024 de la zona / delitos totales de 2024.

## 5. Análisis

1. Limpiar las carpetas con los filtros de la sección 4.
2. Contar delitos por colonia y año, y calcular prediccion_2024.
3. Asignar las 1,000 patrullas con la predicción y con los delitos reales de 2024.
4. Calcular el error por colonia y clasificar las colonias en top, medias y bajas.
5. Calcular el error promedio por grupo, con intervalo de confianza por bootstrap: 1,000 repeticiones, remuestreando colonias dentro de cada grupo, con semilla 25.
6. Repetir el paso 5 con las cuotas sin redondear, para comprobar que el resultado no depende del redondeo.
7. Resumir por zona: error total, % de personal por turno y % de delitos de 2024.

**Métrica:** la predicción se sostiene si el intervalo del error promedio de las colonias medias queda por debajo de 0 y el de las top por encima de 0. Como resumen general reporto las patrullas mal asignadas = Σ|error| / 2.

## 6. Figura objetivo

**Figura 1 (prueba la predicción):** error total por grupo (suma del error de sus colonias), porque fracciones de patrulla por colonia son difíciles de leer.

- Eje X: grupo de colonias (bajas, medias, top).
- Eje Y: patrullas de más (+) o de menos (−) en el grupo, con línea en 0 e intervalos de confianza.
- Confirma si las medias quedan bajo 0 y las top sobre 0. Contradice si las medias quedan en 0 o arriba.

**Figura 2 (contexto por zona):** barras agrupadas.

- Eje X: zona.
- Eje Y: porcentaje.
- Por zona: tres barras de % de personal (turnos 1, 2 y 3) y una barra de % de delitos de 2024.
- Muestra qué zonas tienen menos personal del que sugieren sus delitos.

**Tabla 1 (dónde se equivoca más la asignación):** las 10 colonias con mayor error, con botones para elegir entre tres vistas: las que se quedaron sin patrullas (vista inicial), las que recibieron patrullas de más, y ambas.

## 7. Limitaciones

- **No hay datos de patrullas:** las 1,000 patrullas son un reparto hipotético, no lo que hizo la policía. No puedo decir que la vigilancia causó el cambio.
- **Denuncias no son delitos:** muchos delitos no se denuncian, y la denuncia puede cambiar entre colonias y años.
- **Personal no es patrullaje:** el personal por zona no dice cómo se distribuye dentro de cada colonia.
- **Explicación alternativa (regresión a la media):** las colonias con conteos muy altos en 2022–2023 tienden a bajar solas, y las de en medio a subir, sin que nadie se desplace. Eso produciría la misma Figura 1.

---

## Revisión cruzada

**Revisó:**

Una ambigüedad que encontraste, una predicción que no te parece comprobable con los datos y una sugerencia.
