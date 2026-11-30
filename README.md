# Crimen y vigilancia en la Ciudad de México

Proyecto integrador de los Módulos 1 y 5. Concentración de Economía Aplicada y Ciencia de Datos para el Bien Público. Diciembre de 2026.

## La pregunta

Si la policía asigna patrullas donde un modelo predice más delitos, ¿qué colonias quedan más vigiladas y cuáles menos de lo que deberían?

## El modelo

Juego de inspección con estrategias mixtas: vigilar o no, delinquir o no, del Módulo 1.

## Los datos

Carpetas de investigación de la FGJ de la Ciudad de México, hechos de 2022 a 2024, con delito, fecha, hora, colonia y coordenadas. Están en `datos/`, ya limpios; el archivo `datos/README.md` describe cada variable, la fuente y las limitaciones.

## Qué tienes que hacer

1. **Spec** (`especificacion/plantilla_spec.md`), antes de pedirle código al agente.
2. **Análisis.** Predice los delitos de 2024 por colonia (y, si alcanza, por franja horaria) con lo ocurrido en 2022 y 2023. Identifica dónde se equivoca más el modelo.
3. **Página.** Publica tus resultados en `sitio/index.html`. Debe contener: Un mapa o tabla con las colonias de mayor error de predicción y una discusión de a quién perjudica ese error. Recuerda que los datos son denuncias, no delitos ocurridos.
4. **Bitácora** (`bitacora.md`): qué le pediste al agente, qué salió mal y cómo lo corregiste.
5. **Defensa.** Diez minutos sobre tu página publicada y cinco de preguntas.

## Cómo se califica (10 puntos)

- Spec, incluida la revisión de la spec de un compañero: 2.
- Análisis reproducible y bitácora: 2.
- Página publicada (claridad, figuras legibles, fuentes citadas, liga que funciona): 3.
- Defensa: 3.

Los niveles de cada criterio están en `RUBRICA.md`.

## Calendario

- Lunes 30 de noviembre: asignación del proyecto y taller de GitHub. Spec (una página) antes de las 23:59.
- Martes 1 de diciembre: revisión cruzada de specs y taller de HTML y Vercel. El sitio queda en línea desde ese día, aunque esté vacío.
- Miércoles 2 de diciembre: taller de visualización. Llega con la primera versión de una figura.
- Jueves 3 de diciembre: sesión de trabajo y ensayo. Sitio, repo y bitácora antes de las 23:59.
- Viernes 4 de diciembre: defensa individual sobre la página publicada.

## Instalación (una sola vez)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## El agente

Puedes usar Claude Code (`claude`), Codex (`codex`) o Antigravity (`agy`). Ábrelo dentro de esta carpeta. Las reglas del curso están en `CLAUDE.md`, `AGENTS.md` y `GEMINI.md`, que son idénticos: cada agente lee el suyo. No los modifiques. Anota en la bitácora qué agente usaste.

## Publicación

El código vive en tu repositorio de GitHub. En Vercel, importa el repositorio y pon `sitio` como directorio raíz. Cada cambio que subas a GitHub actualiza la página.
