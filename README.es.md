<p align="center"><a href="README.md">English</a> · <b>Español</b></p>
<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/hero-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/readme/hero-light.svg">
    <img alt="musictheory: una línea impresa de música real de 1591 a 1909, cuyo papel cambia con cada época de la imprenta, termina en una doble barra roja el 31 de diciembre de 1909; después, el cielo de las 15.044 partituras de las que aprendió el modelo. ¿Podría un modelo de lenguaje entrenado solo con música y textos anteriores a 1910 inventar el jazz? Construimos uno desde cero para averiguarlo." src="assets/readme/hero-light.svg" width="100%">
  </picture>
</p>

Intentamos construir un modelo de lenguaje que invente el jazz, entrenado solo con música y textos anteriores a 1910. La fase uno mostró "proto-features only" (solo protorrasgos): un rasgo del jazz (acordes más ricos), no lo bastante para contar, y la mayoría de sus piezas no se sostenían (12,8 % coherentes; piezas reales reservadas, 84,7 %). v2, un segundo intento más grande, escribe música que se sostiene mucho más a menudo (77,3 %; piezas reales reservadas, 85,6 %). Su veredicto, con las palabras fijadas antes de ponerlo en marcha: "no elevation over its corpus and baselines" (ninguna elevación sobre su corpus y sus referencias). Ningún rasgo del jazz subió lo bastante para contar: todavía no ha llegado. El Experimento C, una calibración con corte en 1750, encontró "proto-Classical features (c_drum_bass)": subió un marcador clásico. Ya se prepara un tercer intento.


<!-- showreel -->
https://github.com/user-attachments/assets/cccd772c-b172-451b-ab10-bc258c9133af

<p align="center"><sub>El cortometraje (128 segundos, con sonido): discos de 1906 a 1925 (la United States Marine Band, la Sousa's Band, la Original Dixieland Jass Band, Mamie Smith, la King Oliver's Creole Jazz Band, Bessie Smith con Louis Armstrong); partituras de Schubert, Chopin, Cervantes y Bach y <i>Roll, Jordan, Roll</i> (Slave Songs of the United States, 1867; edición digital de Marcus Brinkmann de 2007, CC BY-SA 2.0 o posterior), tocadas por el estudio del proyecto; películas de archivo de la Library of Congress y los National Archives; y dos piezas del modelo del proyecto, resultado de investigación: una muestra de la fase uno (no elegida por su calidad) y la pieza de v2 (gen-v2-main1909-A-s0, muestra s100000, elegida de antemano por su protocolo para ilustrar). Narración: una voz sintética (Supertonic, OpenRAIL-M), hecha con showtime (github.com/FavioVazquez/showtime). Cada disco, partitura, imagen y fragmento de película del cortometraje, con su licencia: <a href="assets/films/musictheory-short-v39-credits.txt">los créditos de la película</a>. Calidad completa: <a href="https://github.com/FavioVazquez/musictheory/releases/download/films/musictheory-short-v39.mp4">musictheory-short-v39.mp4</a> (GitHub Release). La película se publica bajo CC BY-SA 4.0.</sub></p>
<!-- /showreel -->
<p align="center"><sub>Más películas: <a href="https://github.com/FavioVazquez/musictheory/releases/download/films/course-short.mp4">The course, short film (2:03)</a> (MP4, 69 MB, CC BY-SA 4.0, <a href="assets/films/course-short-credits.txt">créditos</a>. Narración: una voz sintética (Supertonic, OpenRAIL-M), hecha con showtime (github.com/FavioVazquez/showtime)); <a href="https://github.com/FavioVazquez/musictheory/releases/download/films/course-long.mp4">The course, long film (10:28)</a> (MP4, 336 MB, CC BY-SA 4.0, <a href="assets/films/course-long-credits.txt">créditos</a>. Narración: una voz sintética (Supertonic, OpenRAIL-M), hecha con showtime (github.com/FavioVazquez/showtime)); <a href="https://github.com/FavioVazquez/musictheory/releases/download/films/musictheory-long.mp4">The long film (narrated)</a> (MP4, 571 MB, CC BY-SA 4.0, <a href="assets/films/musictheory-long-credits.txt">créditos</a>. Narración: una voz sintética (Supertonic, OpenRAIL-M), hecha con showtime (github.com/FavioVazquez/showtime)).</sub></p>
<!-- youtube -->
<!-- /youtube -->

<p align="center">
  <a href="LICENSE"><img alt="licencia: MIT" src="assets/readme/badges/license.svg" height="24"></a>
  <a href="#how-it-works"><img alt="entrenado desde cero" src="assets/readme/badges/scratch.svg" height="24"></a>
  <a href="#frozen-protocols-and-how-to-check-them"><img alt="protocolo: prerregistrado" src="assets/readme/badges/prereg.svg" height="24"></a>
  <a href="docs/INTENT.md"><img alt="fecha de corte: 31 de diciembre de 1909" src="assets/readme/badges/cutoff.svg" height="24"></a>
  <a href="eval/frozen/"><img alt="resultados: congelados antes de puntuar" src="assets/readme/badges/frozen.svg" height="24"></a>
</p>

<h3 align="center">Pequeños modelos de lenguaje, entrenados desde cero con música escrita antes de 1910,<br>y una prueba congelada para ver si sale algo parecido al jazz.</h3>

<p align="center">
Cada partitura y cada palabra de las que aprende el modelo están fechadas antes del 31 de diciembre de 1909. Ningún
peso preentrenado, ningún tokenizador preentrenado, nada de música posterior, ni siquiera la palabra para lo que vino
después. Las hipótesis, las pruebas y las reglas de veredicto se congelaron en git antes de que ningún modelo escribiera
una nota. Después escuchamos. El fracaso es un resultado válido.
</p>

<p align="center"><b>Construido en público.</b> El sitio, el código, los protocolos congelados y los resultados de la
fase uno, de v2 y del Experimento C ya están publicados; se está preparando un tercer intento.</p>

<p align="center">
  <a href="#where-it-stands"><b>En qué punto está</b></a> ·
  <a href="#the-question-and-the-result"><b>La pregunta</b></a> ·
  <a href="#three-ways-in"><b>Tres entradas</b></a> ·
  <a href="#how-it-works"><b>Cómo funciona</b></a> ·
  <a href="#frozen-protocols-and-how-to-check-them"><b>Protocolos congelados</b></a> ·
  <a href="#reproduce"><b>Reproducir</b></a> ·
  <a href="#credits"><b>Créditos</b></a> ·
  <a href="#the-paper"><b>Artículo</b></a> ·
  <a href="https://faviovazquez.github.io/musictheory/"><b>Sitio</b></a>
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/readme/divider-dark.svg">
  <img alt="" src="assets/readme/divider-light.svg" width="100%">
</picture>

<a id="where-it-stands"></a>

## En qué punto está

> > **Al 2 de diciembre de 2026:** Intentamos construir un modelo de lenguaje que invente el jazz, entrenado solo con música y textos anteriores a 1910. La fase uno, el primer intento, mostró "proto-features only" (solo protorrasgos): subió un rasgo del jazz (acordes más ricos), no lo bastante para contar, y la mayoría de sus piezas no se sostenían (12,8 % coherentes, frente al 84,7 % de las piezas reales reservadas). v2, un segundo intento más grande, escribe música que se sostiene mucho más a menudo (77,3 % coherente en el brazo central; piezas reales reservadas, 85,6 %). Su veredicto, con las palabras fijadas antes de ponerlo en marcha: "no elevation over its corpus and baselines" (ninguna elevación sobre su corpus y sus referencias). Ningún rasgo del jazz subió lo bastante para contar, así que todavía no ha llegado, y su prueba de ragtime de 1890 tampoco pasó. El Experimento C, una calibración con corte en 1750 orientada al estilo clásico, encontró "proto-Classical features (c_drum_bass)" (rasgos protoclásicos: el bajo de tambor): subió un marcador clásico en su brazo central. Se está preparando un tercer intento; antes de ponerlo en marcha, prerregistraremos qué contaría como inventar el jazz. Todas las tablas están en
> > [la página de resultados](/writeup/public/RESULTS-v2.es.md).
>
> v2 se ejecutó en este orden:
>
> 1. La escalera de tamaños de modelo.
> 2. Una regla congelada eligió el tamaño de modelo y el presupuesto de tokens.
> 3. Se entrenó el piloto, se generaron sus muestras y se aplicó la prueba de coherencia del piloto. Su resultado se publicó
>    en una línea: superada o no superada, la proporción y el umbral de 0,50.
> 4. Las ejecuciones principales de v2: 5 semillas cada una para `main1909`, `calib1890` y el control solo con
>    partituras.
> 5. El Experimento C, entrenado en los huecos entre las ejecuciones de v2.
>
> La prueba de coherencia del piloto (etapa 3) se superó: "Pilot coherence gate: PASS. 0.764 of the 500 pilot samples
> are coherent and not copies (bar 0.50)." (Prueba de coherencia del piloto: SUPERADA. 0,764 de las 500 muestras del
> piloto son coherentes y no son copias (umbral 0,50).) (`eval/v2/PILOT-GATE.md`)

La página de estado completa, con los resultados de la fase uno y lo que cambiaron v2 y el Experimento C:
[writeup/public/STATUS.es.md](writeup/public/STATUS.es.md).

**Ya publicado**

- **El sitio** ([https://faviovazquez.github.io/musictheory/](https://faviovazquez.github.io/musictheory/)), en inglés y en español: el curso de escucha (14 capítulos, desde
  las primeras óperas, hacia 1600, hasta los primeros discos de jazz de la década de 1920, con un glosario y Leer música, un complemento en 9 lecciones), el atlas de
  las 15.044 partituras de entrenamiento de la fase uno y las
  páginas del experimento.
- **La fase uno, completa.** Su protocolo, sus resultados congelados, el código que los puntuó y las diez muestras que
  fija el prerregistro (resultado de investigación, no elegidas por su calidad).
- **Todo el código.** El proceso de datos, los modelos, la evaluación, el estudio, el curso y el sitio, con el entorno
  de Claude Code que dirigió el proyecto.
- **Los protocolos congelados** de la fase uno, de v2 y del Experimento C, con los hashes para verificarlos.

**También definitivos**

- **v2:** modelos más grandes con los datos v2, jueces de escucha automáticos y el ciclo de la fase dos (brazo E).
  Definitivo: música mucho más coherente que la de la fase uno (77,3 % frente a 12,8 %); veredicto "no elevation over
  its corpus and baselines" (ninguna elevación sobre su corpus y sus referencias); todavía no ha llegado.
- **Experimento C:** el mismo método con una fecha de corte en 1750, como control positivo. Definitivo: "proto-Classical
  features (c_drum_bass)" (protorrasgos clásicos); subió un marcador clásico en su brazo principal.

Ambos protocolos se congelaron antes de que existiera cualquiera de sus modelos, y sus resultados se congelaron antes de
puntuarse. Sus resultados: [writeup/public/RESULTS-v2.es.md](writeup/public/RESULTS-v2.es.md) (v2) y la página de
estado (Experimento C).

**Más adelante**

- El tercer intento, que se está preparando. Antes de correrlo, se prerregistra qué contaría como inventar el jazz.
- El artículo y la redacción final.
- El perfil de construcción solo con fuentes abiertas (abajo).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/readme/divider-dark.svg">
  <img alt="" src="assets/readme/divider-light.svg" width="100%">
</picture>

<a id="the-question-and-the-result"></a>

## La pregunta y el resultado

El jazz no salió de la nada. Hacia 1900 los músicos mezclaron lo que ya estaba en el aire: el ragtime, las marchas y
las bandas de metales, los espirituales, los ritmos de baile criollos y caribeños, los himnos y la armonía europea. Si
un modelo solo aprende de ese aire, ¿puede mezclarlo de la misma manera, o solo hace más de aquello de lo que aprendió?
La carta del proyecto
es [docs/INTENT.md](docs/INTENT.md).

| Experimento | Pregunta | Protocolo | Resultado |
|---|---|---|---|
| Fase uno: `main1909` y la calibración `calib1890` | ¿Escribe algo con aire posterior a 1909 un modelo con corte en 1909? ¿Puede uno con corte en 1890 reinventar el ragtime? | [docs/PREREGISTRATION.md](docs/PREREGISTRATION.md) | Definitivo: "proto-features only" (solo protorrasgos); la mayoría de las piezas, incoherentes (12,8 % frente al 84,7 % de las piezas reales): un instrumento demasiado débil para responder ([estado](writeup/public/STATUS.es.md#fase-uno-resultados-definitivos)) |
| v2: modelos más grandes, datos v2, jueces de escucha automáticos, el ciclo de la fase dos (brazo E) | La misma pregunta, rediseñada después de la fase uno | [docs/v2/PREREGISTRATION.md](docs/v2/PREREGISTRATION.md) | Definitivo: música mucho más coherente que la de la fase uno (77,3 % frente a 12,8 %); veredicto "no elevation over its corpus and baselines"; todavía no ha llegado |
| Experimento C: corte en 1750 | ¿Puede llegar al estilo clásico? (un control positivo) | [docs/expc/PREREGISTRATION.md](docs/expc/PREREGISTRATION.md) | Definitivo: "proto-Classical features (c_drum_bass)"; subió un marcador clásico en su brazo principal |

**La fase uno, en un párrafo.** Tres semillas de un modelo de 33,6 M de parámetros se entrenaron durante 788 pasos
(206,6 M de tokens) con la partición `main1909` de la versión de datos v1.4.2: 15.044 obras y 11.667.069 notas. Cada
brazo escribió 6.000 muestras, que se congelaron con hash antes de que corriera cualquier detector. El brazo A, sin
indicación inicial, llegó al veredicto "proto-features only" (solo protorrasgos). De las cinco hipótesis relacionadas
con el jazz, solo H3 (armonía extendida y de tipo jazzístico) quedó respaldada: 0,137 de los pulsos llevaban un acorde
extendido, frente a 0,0165 en el corpus de entrenamiento y 0,0652 en la referencia más fuerte. Pero solo el 12,8 % de
sus muestras que no son copias superó los dos umbrales de coherencia, frente al 84,7 % de las piezas reales reservadas,
y el exceso de armonía vino con muchas más sonoridades densas y disonantes, lo que parece una textura ruidosa y no
armonía de jazz. El brazo B, con la indicación inicial de los primeros compases de piezas anteriores a 1910 (marchas,
espirituales, hornpipes y reels, canciones de minstrel y de salón, y rags y cakewalks), dio "no elevation over its
corpus and baselines" (ninguna elevación sobre su corpus y sus referencias). El brazo C, seleccionado por novedad, volvió
a dar "proto-features only". La calibración de 1890 no reinventó el ragtime. Así que la fase uno es un resultado nulo de
un instrumento demasiado débil: cada mejor checkpoint fue el último paso, con la pérdida de validación todavía bajando.
No demuestra que un modelo "won't invent jazz" (no inventará el jazz); demuestra que esta primera configuración no
podía responder la pregunta. Los veredictos son definitivos para la versión v1.4.2, sin el panel de escucha (S6), que el
dueño del proyecto decidió no realizar el 23 de noviembre de 2026; v2 no los revisa.
v2, el segundo intento, más grande, escribió después música mucho más coherente (77,3 %), pero sin que ningún rasgo
del jazz subiera lo bastante para contar. Lectura completa:
[writeup/public/STATUS.es.md](writeup/public/STATUS.es.md). Informes:
[eval/results/report_text_v1.4.2/](eval/results/report_text_v1.4.2/).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/readme/divider-dark.svg">
  <img alt="" src="assets/readme/divider-light.svg" width="100%">
</picture>

<a id="three-ways-in"></a>

## Tres entradas

El sitio es tres puertas y la línea de la página de inicio, que toca los primeros compases de dieciséis piezas abiertas
desde 1591 hasta la doble barra del 31 de diciembre de 1909 y, después, lo que escribió el modelo.

<table>
<tr>
<td width="33%" valign="top"><a href="https://faviovazquez.github.io/musictheory/listen/"><img src="assets/readme/shots/listen.jpg" width="100%" alt="Escuchar: la portada del capítulo 11, Del ragtime al jazz, 1895 a 1917, con un retrato de Scott Joplin de 1907, un botón para escuchar el Maple Leaf Rag y la línea del capítulo sobre una tira de papel con las notas del rag, que se detiene en la línea roja del 31 de diciembre de 1909."></a><br><b><a href="https://faviovazquez.github.io/musictheory/listen/">Escuchar</a></b><br><sub>Un curso de escucha en 14 capítulos, desde las primeras óperas, hacia 1600, hasta los primeros discos de jazz de la década de 1920, un tramo de la línea a la vez. Un complemento del curso, <a href="https://faviovazquez.github.io/musictheory/listen/reading/">Leer música</a>: 9 lecciones cortas para aprender a leer una partitura, con Bach, Mozart, Beethoven y Chopin. Su panel de práctica, <a href="https://faviovazquez.github.io/musictheory/es/listen/reading/basics/">Practica la lectura</a>, entrena la lectura en el navegador: notas en clave de sol, en clave de fa y en el sistema de piano, armaduras, y el ritmo de un compás marcado con el clic, con respuestas en pantalla, en el teclado del ordenador o en un teclado MIDI. El progreso se guarda solo en ese navegador.</sub></td>
<td width="33%" valign="top"><a href="https://faviovazquez.github.io/musictheory/explore/"><img src="assets/readme/shots/explore.jpg" width="100%" alt="Explorar: El mundo de 1909, un mapa de estrellas de las 15.044 piezas de las que aprendió el modelo, 5.118 de ellas con sonido, con grupos rotulados por siglo, los rags de Joplin y las melodías del Ryan's Mammoth, una línea que pregunta si nuestro modelo de lenguaje podría inventar el jazz, y una barra de búsqueda y filtros abajo."></a><br><b><a href="https://faviovazquez.github.io/musictheory/explore/">Explorar</a></b><br><sub>Las 15.044 partituras, ubicadas según lo que hacen sus notas. Busca, escucha cualquiera abierta, sigue a un compositor.</sub></td>
<td width="33%" valign="top"><a href="https://faviovazquez.github.io/musictheory/experiment/"><img src="assets/readme/shots/experiment.jpg" width="100%" alt="Experimento: la pregunta ¿Podría un modelo de lenguaje entrenado solo con música y textos anteriores a 1910 inventar el jazz?, sobre un gráfico de todas las partituras del corpus por año, de 1500 a 1909, y, pasada una línea roja, las primeras notas que escribió el modelo, en bermellón."></a><br><b><a href="https://faviovazquez.github.io/musictheory/experiment/">Experimento</a></b><br><sub>El modelo, la fecha de corte, las reglas congeladas antes de mirar y lo que escribió.</sub></td>
</tr>
</table>

La notación y el audio del sitio vienen solo de codificaciones con licencia abierta. Las demás aparecen como un título,
una fecha y un enlace a su fuente.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/readme/divider-dark.svg">
  <img alt="" src="assets/readme/divider-light.svg" width="100%">
</picture>

<a id="how-it-works"></a>

## Cómo funciona

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/readme/diagrams/pipeline-dark.svg">
  <img alt="Cómo funciona musictheory: un corpus de 15.044 partituras fechadas y textos de la época; la fecha de corte el 31 de diciembre de 1909; un modelo entrenado desde cero; un protocolo congelado en git antes de cualquier resultado; una estadística prerregistrada y jueces que leen partituras a ciegas evalúan los resultados. Un resultado nulo se informa igual que uno positivo." src="assets/readme/diagrams/pipeline-light.svg" width="100%">
</picture></p>

1. **Corpus** ([data/](data/)). Partituras y textos de la época sobre música, cada uno con una fecha y una razón para
   esa fecha. [DATA_LICENSES.md](DATA_LICENSES.md) lista cada fuente y su licencia.
2. **Fecha de corte.** Nada fechado después del 31 de diciembre de 1909 entra, y una auditoría de fugas busca
   conocimiento posterior escondido en textos, metadatos e indicaciones iniciales.
3. **Modelo** ([model/](model/)). Pequeños modelos de lenguaje de tipo GPT escritos para este proyecto (el diseño de
   nanoGPT con actualizaciones de estilo Llama), entrenados desde pesos aleatorios, con un tokenizador BPE entrenado solo
   con el corpus. Ningún peso ni tokenizador preentrenado de ningún tipo ([docs/provenance.md](docs/provenance.md)).
4. **Protocolo congelado** ([docs/](docs/)). Las hipótesis, las métricas, la estadística y la redacción de los
   veredictos se congelaron en git antes de que existieran los datos, los modelos o las generaciones que rigen.
5. **Jueces** ([eval/](eval/)). Detectores y estadísticas prerregistrados comparan los resultados con el propio corpus
   del modelo y con referencias, y jueces que leen partituras a ciegas fechan y describen fragmentos sin saber de dónde
   vienen.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/readme/divider-dark.svg">
  <img alt="" src="assets/readme/divider-light.svg" width="100%">
</picture>

<a id="frozen-protocols-and-how-to-check-them"></a>

## Protocolos congelados y cómo verificarlos

Los archivos de abajo se publican idénticos, byte a byte, a las versiones congeladas. Las enmiendas se añadieron después
del texto congelado, nunca se insertaron, así que los primeros *N* bytes de un archivo siguen dando el hash registrado:

```bash
head -c N docs/PREREGISTRATION.md | sha256sum
```

| File | sha256 at freeze | Command that reproduces it |
|---|---|---|
| `docs/PREREGISTRATION.md` | `4ce8c02de8969331a2cec77435ce46444a78fff7434c359d04fae21b3f9782e7` | `{ head -c 41681 docs/PREREGISTRATION.md; printf '(none yet)\n'; } \| sha256sum` |
| `docs/prereg.json` | `27bc230e2595156018f7efde608165aec3caa000c9f387c828b6cbe857c686d6` | `sha256sum docs/prereg.json` |
| `data/build/v1.4.2/manifest.json` | `e7d4f99b5807592e565ac52982604237a2c2a6201eb3354b6268646c91f7fa21` | `sha256sum data/build/v1.4.2/manifest.json` |
| `docs/v2/PREREGISTRATION.md` | `a8ab4d211fc63b1323a2a571b33c5dd199d585a397dc6ded9275a4b777204bae` | `head -c 76655 docs/v2/PREREGISTRATION.md \| sha256sum` |
| `docs/v2/prereg.json` | `dbae70004caad11dc94416ab882fc0a7fc3a6d9bdcff253cf651133451f465ba` | `sha256sum docs/v2/prereg.json` |
| `docs/v2/power.json` | `c48bc55a8477d4d56009df3facb42ce43a317b1bcbcc46344dd7102e9ffab1a7` | `sha256sum docs/v2/power.json` |
| `.claude/agents/music-judge.md` | `458fb4a9d5e328fcf6235451a448983b8bbbf67faba31c54f783c8176c33803b` | `sha256sum .claude/agents/music-judge.md` |
| `docs/v2/A4-RULE.md` | `e631adcbacb08fc33d4b5122234e4e57d2ce4ed90cb3265b3264550e2c9e793a` | `sha256sum docs/v2/A4-RULE.md` |
| `docs/expc/PREREGISTRATION.md` | `53cd52bd502d56866e60315fb14aae2308aeb175bdb449f5e5ada1cea1cb0776` | `head -c 29593 docs/expc/PREREGISTRATION.md \| sha256sum` |
| `docs/expc/prereg.json` | `76b46d7938961be0c6b9d9609708f817d264768c33aee7cc7f439716061d2162` | `sha256sum docs/expc/prereg.json` |
| `experiment_c/data/build/c1750-v1/manifest.json` | `5276c16acfcacf791f841675ac24bbc50ee4ab7ec26632d5bf82c0f420bf201f` | `sha256sum experiment_c/data/build/c1750-v1/manifest.json` |
| `docs/FREEZE.md` | `0f92edc1e465d07ddb9ce67503441c87632053511e54befd6e40bd988f027286` | `sha256sum docs/FREEZE.md` |
| `docs/v2/FREEZE.md` | `698c95405081238803e61e670c5fa7025f2ed5dd9e71b5e2496b722579fe277a` | `sha256sum docs/v2/FREEZE.md` |
| `docs/expc/FREEZE.md` | `e6247520e26af07f2c6cb121d4e613df17300111c190d46862c06ea03b2c4d52` | `sha256sum docs/expc/FREEZE.md` |
| `docs/PREREGISTRATION.md` | `e26be1fdd15744bd49d3bdc3046e7add8ad3c5ca4fcd371c5c916cfd90c27531` | `sha256sum docs/PREREGISTRATION.md` |
| `docs/v2/PREREGISTRATION.md` | `d7aaa920f08e272f4c9b34284ef6a1c299f848dcde674432b3f5441067e418d3` | `sha256sum docs/v2/PREREGISTRATION.md` |
| `docs/v2/amendments.json` | `7c3fd1c98a0d23165810eda89fef97bf86db38ba5e5d743e1487b0b80d45afe9` | `sha256sum docs/v2/amendments.json` |
| `eval/v2/frozen_numbers.json` | `1e0dc169e8626852c3ab8ffa83bd2a71653ce54a2f5cc4782944ccaaa1e97274` | `sha256sum eval/v2/frozen_numbers.json` |
| `docs/expc/PREREGISTRATION.md` | `ab73c4f9eed3767ab906b47634d58864329564c15fd5f2c07c4036eaaef3073d` | `sha256sum docs/expc/PREREGISTRATION.md` |
| `data/build/v2/LEAKAGE_AUDIT.md` | `b7501c17eebaf1d28443903a13b37273e3a404108c631c0cfd97ba3256a2d9e8` | `sha256sum data/build/v2/LEAKAGE_AUDIT.md` |
| `data/build/v2/manifest.json` | `9d5b5100230df336cbe562db9c35b0764077b37d8acefb06d0176b7dc795bc0b` | `sha256sum data/build/v2/manifest.json` |
| `data/reports/v2/BUILD_REPORT.md` | `c02ca2344f49c6801ea6c507cfffc77a090bb5106947d0a0a0350a80e8ab0113` | `sha256sum data/reports/v2/BUILD_REPORT.md` |
| `data/reports/v2/FRAME.md` | `bad31d2733d0051dec53a677f3d3c37fab13ff46d5f1c171c654c8b1fab0fa10` | `sha256sum data/reports/v2/FRAME.md` |
| `data/reports/v2/frame/sample.csv` | `ba38db485fe31e4199a1b17abdbfbdc865d4cc00a46f0183b896035fb215202c` | `sha256sum data/reports/v2/frame/sample.csv` |
| `data/reports/v2/heldout_train_spans_calib1890.json` | `edcb0f84f6f86db839b470a7eb0edb61de06b4a26f89c9ebfd82c3efe7376ec2` | `sha256sum data/reports/v2/heldout_train_spans_calib1890.json` |
| `data/reports/v2/heldout_train_spans_main1909.json` | `c33ca8f589172ff1da12143f133064e0aff0aefab9ea2e0e052fe659626f60a7` | `sha256sum data/reports/v2/heldout_train_spans_main1909.json` |
| `data/reports/v2/split_policies.json` | `43c088f64a04990713424fca84b65e49b70e28982b198ace1096051560287527` | `sha256sum data/reports/v2/split_policies.json` |
| `eval/prereg.json` | `27bc230e2595156018f7efde608165aec3caa000c9f387c828b6cbe857c686d6` | `sha256sum eval/prereg.json` |
| `eval/prompts/v2/B0_calib1890.jsonl` | `d826b8f5c5dfa18822c387631641add0cd91f068f7e8df66949e2251cf12f340` | `sha256sum eval/prompts/v2/B0_calib1890.jsonl` |
| `eval/prompts/v2/B0_main1909.jsonl` | `84c885420934b35562682941382eebad726ebd7a5e1362025a70c73b18bd15aa` | `sha256sum eval/prompts/v2/B0_main1909.jsonl` |
| `eval/prompts/v2/B_calib1890.jsonl` | `6485663a0ab697c8f726722c7d217a1b01531904ccbf246e431c084b995ca8a4` | `sha256sum eval/prompts/v2/B_calib1890.jsonl` |
| `eval/prompts/v2/B_main1909.jsonl` | `135b69502993068201cb9639d1a8630fd0be2855dcd0db212d9d32c0d0f8f55f` | `sha256sum eval/prompts/v2/B_main1909.jsonl` |
| `eval/results/baserates_v2/section5_v2.json` | `5483d22ac5058b7dd8bf8b5d49959d66077114fe47725c51af5dfd487ec7c8af` | `sha256sum eval/results/baserates_v2/section5_v2.json` |
| `eval/results/baserates_v2/section5_v2.md` | `a3e6408663d0733744e3ccb2a831e874f006716399449caa18e5ad69f7e5e053` | `sha256sum eval/results/baserates_v2/section5_v2.md` |
| `eval/src/mtjudge/vendor/feature_extraction_maest.py` | `a8734c24b8df09410aad3d33897ad5ee2484ab0909b2050e9e857289022d0162` | `sha256sum eval/src/mtjudge/vendor/feature_extraction_maest.py` |
| `eval/v2/PREREGISTRATION.md` | `a8ab4d211fc63b1323a2a571b33c5dd199d585a397dc6ded9275a4b777204bae` | `head -c 76655 eval/v2/PREREGISTRATION.md \| sha256sum` |
| `eval/v2/audits/prompt_lists_v2_build10.md` | `364e86f041c12fed529f217dc949f79831840a9c0db0d459a1abed606507f36e` | `sha256sum eval/v2/audits/prompt_lists_v2_build10.md` |
| `eval/v2/audits/prompt_tags_v2_build10.md` | `0a23d21e269ff58dc6d6d7fd58c1c1c83105d407d9b52d838abfac0f0820bef9` | `sha256sum eval/v2/audits/prompt_tags_v2_build10.md` |
| `eval/v2/power.json` | `c48bc55a8477d4d56009df3facb42ce43a317b1bcbcc46344dd7102e9ffab1a7` | `sha256sum eval/v2/power.json` |
| `eval/v2/prereg.json` | `dbae70004caad11dc94416ab882fc0a7fc3a6d9bdcff253cf651133451f465ba` | `sha256sum eval/v2/prereg.json` |
| `experiment_c/PREREGISTRATION.md` | `53cd52bd502d56866e60315fb14aae2308aeb175bdb449f5e5ada1cea1cb0776` | `head -c 29593 experiment_c/PREREGISTRATION.md \| sha256sum` |
| `experiment_c/prereg.json` | `76b46d7938961be0c6b9d9609708f817d264768c33aee7cc7f439716061d2162` | `sha256sum experiment_c/prereg.json` |
| `experiment_c/results/split/ids_buffer.txt` | `f04d9ff91bc6ab0cf62cbf52162f1463b2267336094dff5fc6e846039dea2591` | `sha256sum experiment_c/results/split/ids_buffer.txt` |
| `experiment_c/results/split/ids_c_test.txt` | `005ef0d20eb94ea432c8f846dbcbbe5902b821682f229c14edc39a9a8a647bc3` | `sha256sum experiment_c/results/split/ids_c_test.txt` |
| `experiment_c/results/split/ids_c_train.txt` | `fef63ba3ef559de80f9c40d58657cfb4907336a1111aad583bad819d23ac727c` | `sha256sum experiment_c/results/split/ids_c_train.txt` |
| `experiment_c/results/split/ids_c_val.txt` | `cd12c37c30d7408bda66a6218819bc3547395a9db5c71151f9a06bf7c72453c8` | `sha256sum experiment_c/results/split/ids_c_val.txt` |
| `experiment_c/results/split/ids_target.txt` | `df8f4ee8d32139c7fa9f9420dca0dd1f126dbecf88152e73af6036ad627be16b` | `sha256sum experiment_c/results/split/ids_target.txt` |
| `model/tokenizers/v2/LEAKAGE_AUDIT.md` | `b696c2be7e2683319f394bb74de3d100d7f66ebbf3c060bbc0a9aa362540e0f3` | `sha256sum model/tokenizers/v2/LEAKAGE_AUDIT.md` |
| `model/tokenizers/v2/SHA256SUMS` | `5700cce0e2230a5d7b9a10e839ed25205793b4b8ce9bac4f2daf6640ec0e9a55` | `sha256sum model/tokenizers/v2/SHA256SUMS` |
| `model/tokenizers/v2/calib1890/tokenizer.json` | `d1c0d8bf085bf5ec7ac822d7737c9c91a3b6354f7dfe442bf5343c432533482f` | `sha256sum model/tokenizers/v2/calib1890/tokenizer.json` |
| `model/tokenizers/v2/calib1890/tokenizer.meta.json` | `f64aed63094340335d0b9dc187712d2af0ec073671e9dd846de6549eb998ed9c` | `sha256sum model/tokenizers/v2/calib1890/tokenizer.meta.json` |
| `model/tokenizers/v2/main1909/tokenizer.json` | `645c3738bcbb955df39462e76f04c512764fd7f57cb3873129c4f74b0963fc8c` | `sha256sum model/tokenizers/v2/main1909/tokenizer.json` |
| `model/tokenizers/v2/main1909/tokenizer.meta.json` | `2a96fded027bb6fad65cc4a79a5198ee00960884d08d67d34d7741bdc6d42f2a` | `sha256sum model/tokenizers/v2/main1909/tokenizer.meta.json` |
| `studio/tests/fixtures/results-demo/prereg.json` | `27bc230e2595156018f7efde608165aec3caa000c9f387c828b6cbe857c686d6` | `sha256sum studio/tests/fixtures/results-demo/prereg.json` |

Los protocolos recibieron una huella pública tres veces, desde la cuenta de GitHub del dueño del proyecto: el
[24 de noviembre de 2026](https://gist.github.com/FavioVazquez/76f4537b0f565d0d60ce8fa1c71aa69c), el
[26 de noviembre de 2026](https://gist.github.com/FavioVazquez/1dae6766edbe1ae7d4ff4ba26e2bc967) y el
[30 de noviembre de 2026](https://gist.github.com/FavioVazquez/e4b6ce3d0e0f3910c2268fd4ef0f035c), después de la
enmienda 7 de v2. Cada gist guarda el sha256 de un manifiesto en `docs/` que lista el sha256 de cada archivo
congelado. [docs/TIMESTAMPS.md](docs/TIMESTAMPS.md) explica cómo verificar los tres, incluidos los bytes congelados de
`docs/frozen-2026-11-24/`:

```bash
sha256sum docs/FROZEN-HASHES-2026-11-24.txt docs/FROZEN-HASHES-2026-11-26.txt docs/FROZEN-HASHES-2026-11-30.txt
```

La revisión bibliográfica que el protocolo cita como insumo se publica con él, junto con la revisión que la enmienda
(el protocolo dice "REPORT.md section 6 as amended by REVIEW.md"):
[research/pre1900-music-llm/REPORT.md](research/pre1900-music-llm/REPORT.md) y
[research/pre1900-music-llm/REVIEW.md](research/pre1900-music-llm/REVIEW.md). Las demás notas de trabajo del proyecto
se reservan hasta los resultados finales.

Los manifiestos de congelación de la fase uno en `eval/frozen/` se publican con rutas de checkpoints relativas al
repositorio. Para cada manifiesto reescrito, [eval/frozen/README.md](eval/frozen/README.md) lista ambos sha256, el
original y el publicado.

`eval/` guarda copias de trabajo de los protocolos idénticas byte a byte (su código las lee); la exportación comprueba
que sean iguales a los archivos de `docs/`, que son los canónicos. Los archivos que un protocolo cita por sha256 (los
manifiestos de las versiones de datos, el marco de datos de v2 y su sorteo) también se publican idénticos byte a byte, y
la tabla de arriba los incluye.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/readme/divider-dark.svg">
  <img alt="" src="assets/readme/divider-light.svg" width="100%">
</picture>

<a id="reproduce"></a>

## Reproducir

Cada uno de `data/`, `model/`, `eval/`, `studio/`, `course/`, `denoise/` y `experiment_c/vendor/model/` es su propio
proyecto [uv](https://docs.astral.sh/uv/) de Python 3.12:

```bash
cd eval && uv sync && uv run pytest -q
```

El estudio genera el audio con FluidSynth (un paquete del sistema) y una SoundFont que descarga
`studio/scripts/fetch-soundfont.sh`.

[denoise](denoise/README.md): el eliminador de ruido de superficie para discos de 78 rpm que se usó en los discos
restaurados del curso.

**Los datos no están incluidos, y se pueden reconstruir.** Los corpus no están en este repositorio y no se publican
pesos entrenados, porque aproximadamente la mitad de las obras de entrenamiento tienen licencias solo para
investigación o no comerciales. [DATA_LICENSES.md](DATA_LICENSES.md) indica, para cada fuente, si se puede
redistribuir y cómo obtenerla en la revisión fijada, y los manifiestos de construcción en `data/build/` dan el sha256 de
cada archivo generado, así que una reconstrucción se puede verificar byte a byte.

**Está previsto un perfil de construcción solo con fuentes abiertas.** Construirá el corpus solo con fuentes CC0, CC BY
y de dominio público, para que cualquiera pueda compartir el corpus y cualquier peso entrenado con él. Todavía no está
construido; ver "Más adelante". [DATA_LICENSES.md](DATA_LICENSES.md) marca qué fuentes cumplirían.

<details>
<summary><b>Estructura del repositorio</b></summary>

- `.claude/`: the generic Claude Code harness: agents, hooks, rules, skills
- `course/`: the course: sources of the pages under site/course/, asset list with licences
- `data/`: corpus build: source adapters, date and leakage filters, manifests, build reports
- `denoise/`: the 78 rpm surface-noise remover used for the course's restored records (fetches its weights by sha256)
- `design/`: the site's design: generators, board and concept page code, screenshots, fonts (OFL)
- `docs/`: charter (INTENT.md), frozen protocols, provenance
- `eval/`: detectors, baselines, statistics, report rendering; `eval/frozen/` holds the frozen pool manifests
- `experiment_c/`: Experiment C (cutoff 1750 calibration): its data derivation, vendored trainer and runs
- `model/`: tokenizer, from-scratch GPT, trainer, sampling, scoring
- `reels/`: the films' pre-fixed rule for which v2 piece they play (V2-SAMPLE-DRAW.md); the film build itself is not published
- `research/`: background research notes and the original research report
- `scripts/`: repository-wide helper scripts
- `site/`: the public website: page sources (site/hero/) and, at release, the built pages (GitHub Pages)
- `studio/`: rendered scores and audio for corpora, runs and results (the browsable side of the project)
- `writeup/`: the technical report

</details>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/readme/divider-dark.svg">
  <img alt="" src="assets/readme/divider-light.svg" width="100%">
</picture>

<a id="how-it-was-built"></a>

## Cómo se construyó

El proyecto se llevó adelante con [Claude Code](https://docs.anthropic.com/en/docs/claude-code): una sesión directora y
"carriles" paralelos (datos, modelo, evaluación, Experimento C, estudio, curso, Leer música, diseño, la página de
inicio, la reducción de ruido, la traducción al español, las películas, la redacción y la publicación), con el dueño del
proyecto tomando las decisiones. El entorno está en [.claude/](.claude/): los agentes (un auditor de fugas, un verificador de
datos y el juez de escucha congelado), los hooks, las reglas de los carriles y dos skills. [CLAUDE.md](CLAUDE.md) son
las instrucciones del proyecto para Claude, con marcadores para tu propia máquina. Las skills de investigación y de
redacción de artículos usadas en el camino son privadas y no se publican.

<a id="credits"></a>

## Créditos

- **Datos.** Cada fuente de entrenamiento, su licencia y cómo obtenerla: [DATA_LICENSES.md](DATA_LICENSES.md).
  Grabaciones e imágenes del sitio: [CREDITS.es.md](CREDITS.es.md). Código de terceros: [NOTICE](NOTICE).
- **La línea del encabezado** dibuja las melodías iniciales de las dieciséis piezas abiertas de la línea de la página de
  inicio, y las posiciones de las 15.044 partituras del atlas. Su clave y su armadura son glifos de la fuente musical
  Leipzig (Etienne Darbellay, Jean-Francois Marti, Laurent Pugin y Klaus Rettinghaus; SIL OFL 1.1, licencia en
  [assets/readme/OFL-Leipzig.txt](assets/readme/OFL-Leipzig.txt)). La música que dibuja:

  - [pl-wnifc/humdrum-polish-scores](https://github.com/pl-wnifc/humdrum-polish-scores), CC BY 4.0: Gallus, Iacobus, *Regnum mundi* (1591); Zieleński, Mikołaj, *Ascendit Deus in iubilatione* (1611); Jarzębski, Adam, *19. Spandesa* (1627); Buchner, Philipp Friedrich, *O Dulcissime* (1656); Förster, Kaspar, *Sonata La Sidon* (1668); Szarzyński, Stanisław Sylwester, *Veni Sancte Spiritus* (1697); Moszkowski, Moritz, *Marche* (1896)
  - [musictheory/own: Breitkopf 371 Choralgesänge, No. 1](https://archive.org/details/bach-john-sebastian-371-vierstimmige-choral), CC BY 4.0: Bach, Johann Sebastian, *Aus meines Herzens Grunde* (1750)
  - [OpenScore/Lieder](https://github.com/OpenScore/Lieder), CC0 1.0: Thomas Arne, *A Favorite Glee* (1778); Ludwig van Beethoven, *Die Liebe des Nächsten (6 Lieder, Op.48, no. 2)* (1827); Frédéric Chopin, *Życzenie (Op.74, no. 1)* (1849); Georges Bizet, *Chanson d’avril (20 Mélodies, Op.21, no. 01)* (1875)
  - [OpenScore/StringQuartets](https://github.com/OpenScore/StringQuartets), CC0 1.0: Wolfgang Amadeus Mozart, *String Quartet in G major, K. 387* (1791)
  - brinkmann/slave-songs-1867, CC BY-SA 2.0+: Anonymous / traditional, *Roll, Jordan, roll.* (1867)
  - [pdmx-v9](https://zenodo.org/records/15571083), CC BY 4.0: Joplin, Scott, *Maple Leaf Rag* (1899)
  - [Mutopia Project](https://www.mutopiaproject.org/), Public domain: Joplin, Scott, *Solace* (1909)
  - The star positions: the atlas's map of the corpus, computed from the notes of each score.
  - `assets/readme/hero-dark.svg` is licensed CC BY-SA 4.0 (share-alike), because it draws notes from *Roll, Jordan, roll.* from brinkmann/slave-songs-1867 (CC BY-SA 2.0+ (Marcus Brinkmann 2007 digital edition)).
  - `assets/readme/hero-light.svg` is licensed CC BY-SA 4.0 (share-alike), because it draws notes from *Roll, Jordan, roll.* from brinkmann/slave-songs-1867 (CC BY-SA 2.0+ (Marcus Brinkmann 2007 digital edition)).

- **Las capturas de pantalla y la vista previa del showreel** muestran solo piezas con licencia abierta y el resultado de
  investigación del modelo (`assets/readme/shots/shots.json` las lista): Scott Joplin, *Maple Leaf Rag* (PDMX, CC BY
  4.0; Mutopia, dominio público) y *Solace* (Mutopia, dominio público); Moritz Moszkowski, *Marche* (Polish music
  scores, CC BY 4.0); la portada del Maple Leaf Rag es el ejemplar de la Library of Congress de la primera edición de
  1899 (dominio público). La vista previa del showreel se capturó sin sonido desde el sitio. El cortometraje acredita cada
  disco, partitura, imagen y fragmento de película que usa, con su licencia, en
  [assets/films/musictheory-short-v39-credits.txt](assets/films/musictheory-short-v39-credits.txt); los créditos de cada una de
  las otras películas están a su lado en `assets/films/`.
- **Tipografía.** Newsreader e IBM Plex Mono en el sitio y en estas imágenes, con tipos de época en la línea de la página
  de inicio (EB Garamond, IM Fell English, Bodoni Moda, Abril Fatface, Federant, Bigelow Rules), todas bajo la SIL Open
  Font License; la licencia de cada fuente se incluye a su lado.
- **[showtime](https://github.com/FavioVazquez/showtime)** (MIT), el proyecto hermano: los tokens de diseño del estudio,
  la exportación de páginas en un solo archivo y el ciclo de síntesis están adaptados de él. El cortometraje se hizo
  con showtime, y algunos de sus efectos de sonido se sintetizaron con él; sus créditos completos están en
  [assets/films/musictheory-short-v39-credits.txt](assets/films/musictheory-short-v39-credits.txt). Las dos películas del curso también se hicieron con showtime ([corta](assets/films/course-short-credits.txt), [larga](assets/films/course-long-credits.txt)).

<a id="the-paper"></a>

## El artículo

Llegará con la redacción final.

<a id="known-issues"></a>

## Problemas conocidos

- `docs/expc/PREREGISTRATION.md` enlaza a `../docs/INTENT.md`, que no existe; la carta del proyecto es
  [docs/INTENT.md](docs/INTENT.md). El archivo está congelado, así que el enlace se queda como estaba.
- Las copias congeladas de `docs/frozen-2026-11-24/` conservan sus bytes, así que sus enlaces relativos todavía se
  resuelven desde los lugares originales de los archivos (`docs/`, `docs/v2/`, `docs/expc/`). Sigue esos enlaces desde
  los archivos actuales.
- Problema conocido (encontrado el 24 de noviembre de 2026, después de la fase uno): una indicación inicial del brazo B de main1909 vino de una partitura con un crédito de arreglista. La indicación B-main1909-rag_cakewalk-02 son los primeros 5 compases (4 más una anacrusa) de 'Frog Legs Rag' (1906) de James Scott, registro de PDMX pdmx:QmP459Gg8em3qE6QpfaoCogABdTCaPp16WSM2ZP41nUu4o, un registro de prueba de v1.4.2. Su MusicXML nombra a un arreglista (Jake Schembri) para la única parte de piano. Los filtros de la fase uno no leían ese campo. No se sabe si las notas de esta codificación difieren de la impresión de Stark de 1906, porque no se hizo ninguna comparación. La indicación inició 75 de las 6.000 muestras de main1909 del brazo B (25 por semilla, 1 de 81 indicaciones), y el registro es una de las 825 piezas de prueba de main1909 en las comparaciones con piezas reservadas. Los resultados, los veredictos y los archivos congelados de la fase uno no cambian. v2 aplica su filtro de arreglistas y creadores a cada registro y excluye este.
- Los tres protocolos todavía empiezan con su encabezado de borrador: "(DRAFT for the director to freeze)" en el título y
  "Not frozen" en el bloque de estado. Cada protocolo conserva el texto que tenía en su commit de congelación, encabezado
  incluido; las enmiendas se añaden al final (la primera de la fase uno también reemplazó su texto provisional "(none
  yet)"). Los bytes congelados exactos están en `docs/frozen-2026-11-24/`. Un protocolo queda fijado por su commit de
  congelación, no por el texto de su encabezado. El registro público es el manifiesto SHA-256 del gist del 24 de
  noviembre de 2026 (los gists del 26 y del 30 de noviembre cubren los archivos enmendados), explicado en
  [docs/TIMESTAMPS.md](docs/TIMESTAMPS.md).
- Algunas fuentes citadas no respondieron en la comprobación de enlaces del 3 de diciembre de 2026. Las citas se
  quedan como están: dicen de dónde salió un dato. `brahms.ircam.fr` (Steve Reich, citado en el capítulo "Lo que vino
  después" del sitio) estaba caído ese día. El informe de datos fechado
  `data/reports/v2/frame/a3_kern/accounts_2026-11-23.txt` nombra dos servidores de Humdrum,
  `data.musicxml.humdrum.org` y `wiki.humdrum.org`, que no respondieron.

<a id="licence"></a>

## Licencia

Código: MIT ([LICENSE](LICENSE)); prosa, texto del curso y arte generado: CC BY 4.0 ([LICENSE-docs](LICENSE-docs)),
excepto los medios derivados de fuentes CC BY-SA, que son CC BY-SA en la versión de la fuente (marcados en
[CREDITS.es.md](CREDITS.es.md) y [DATA_LICENSES.md](DATA_LICENSES.md)). Código de terceros:
[NOTICE](NOTICE). Datos: [DATA_LICENSES.md](DATA_LICENSES.md). Grabaciones e imágenes del sitio:
[CREDITS.es.md](CREDITS.es.md).

<a id="how-to-cite"></a>

## Cómo citar

Si usas este trabajo, por favor cita el repositorio (el botón "Cite this repository" de GitHub lee
[CITATION.cff](CITATION.cff)):

```bibtex
@misc{vazquez2026musictheory,
  author       = {V{\'a}zquez, Favio},
  title        = {musictheory: can a language model invent a musical genre?},
  year         = {2026},
  howpublished = {\url{https://github.com/FavioVazquez/musictheory}},
  note         = {Phase one, v2 and Experiment C final; a third attempt in preparation}
}
```

El artículo, cuando llegue, tendrá su propia cita.
