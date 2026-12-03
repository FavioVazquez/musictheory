# Estado del proyecto: ¿puede un modelo de lenguaje inventar un género musical?

Estado al 2 de diciembre de 2026. La fase uno terminó y sus resultados son definitivos. v2, el segundo intento, a mayor escala, tiene los veredictos de sus ejecuciones principales. El Experimento C, una calibración sobre un cambio de estilo anterior, tiene su veredicto definitivo. v2 escribió música mucho más coherente que la fase uno (77,3 % frente a 12,8 %). La fase uno, v2 y el Experimento C son definitivos; se está preparando un tercer intento. Todas las tablas
están en la página de resultados ([RESULTS-v2.es.md](RESULTS-v2.es.md)). Cada número de esta página viene de un
archivo de este repositorio, que se nombra junto a él.

## La pregunta

El jazz no se inventó de la nada. Hacia 1900-1917, los músicos combinaron lo que ya existía: el ragtime, las marchas y
las bandas de metales, los espirituales, la música de baile del minstrel y del cakewalk, los ritmos criollos y
caribeños, el blues temprano, los himnos y la armonía europea. Supongamos que a un modelo de lenguaje se le da solo la
música que la gente podía conocer *antes* del jazz. ¿Puede producir por sí mismo algo parecido al jazz? Dicho de forma
más amplia: ¿puede un modelo inventar, en lugar de recombinar lo que ha visto? El jazz es el primer caso de prueba
porque es una invención bien documentada cuyos ingredientes podemos nombrar y cuyo desenlace conocemos. (Carta del
proyecto: `docs/INTENT.md`.)

Los modelos se entrenan desde cero, con pesos inicializados al azar y su propio tokenizador. Solo ven partituras y
prosa en inglés fechadas el 31 de diciembre de 1909 o antes. Una obra cuenta solo si se compuso a más tardar en esa fecha y, si
se publicó, si su primera publicación fue también a más tardar entonces. Las obras sin fecha quedan fuera. Un segundo experimento,
de "calibración", usa el mismo proceso con una fecha de corte en 1890 y sin nada de ragtime. Pregunta si el proceso
puede reinventar un estilo que podemos verificar: el ragtime.

## Fase uno: resultados definitivos

La fase uno entrenó tres semillas de un modelo de 33,6 M de parámetros durante 788 pasos (206,6 M de tokens) con la
versión de datos v1.4.2. Para el experimento principal, `main1909`, la partición de entrenamiento tenía 15.044 obras y
11.667.069 notas. Cada brazo produjo 6.000 muestras (2.000 por semilla). Las muestras generadas se congelaron con hash y
se registraron en un commit antes de que corriera cualquier detector o puntuación. Los veredictos de abajo se citan de
los tres informes aprobados el 23 de noviembre de 2026 (`eval/results/report_text_v1.4.2/`). Las fórmulas de veredicto se
citan en inglés, tal como aparecen en los informes, con su traducción entre paréntesis.

- **Experimento principal, brazo A (sin indicación inicial, el brazo central): "proto-features only" (solo
  protorrasgos).** De las cinco hipótesis relacionadas con el jazz (H1-H5), solo H3, la armonía extendida y de tipo
  jazzístico, queda respaldada. La proporción de pulsos que llevan un acorde extendido es 0,137, frente a 0,0165 en el
  corpus de entrenamiento y 0,0652 en la referencia más fuerte (piezas de entrenamiento con las alturas barajadas).
  Pero solo 767 de las 6.000 muestras eran lo bastante coherentes para analizarlas: el 12,8 % de las muestras que no son
  copias supera los dos umbrales de coherencia, frente al 84,7 % de las piezas reales reservadas. El exceso de armonía
  viene además con muchas más sonoridades de cinco clases de altura (0,179 frente a 0,0482) y ventanas politonales
  (0,133 frente a 0,00983) que las que tiene el corpus (métricas descriptivas, no sometidas a prueba). Esto parece una
  textura densa y ruidosa, no armonía de jazz.
- **Experimento principal, brazo B (con la indicación inicial de los primeros compases de piezas anteriores a 1910: marchas,
  espirituales, hornpipes y reels, canciones de minstrel y de salón, y rags y cakewalks): "no elevation over its
  corpus and baselines" (ninguna elevación sobre su corpus y sus referencias).** Es el brazo confirmatorio más coherente
  (n = 1.968; 32,8 % coherente), y ninguna de sus hipótesis queda respaldada.
- **Experimento principal, brazo C (seleccionado por novedad): "proto-features only" (solo protorrasgos).** Ninguna de
  H1-H5 queda respaldada. H6 (modernismo coherente) queda respaldada, pero el criterio de coherencia falla, así que
  esto no cuenta como una deriva postonal coherente.
- **Calibración (1890, sin ragtime): el proceso no reinventó el ragtime.** El brazo A vuelve a dar "proto-features
  only" (solo protorrasgos) (H3 respaldada: 0,114 frente a 0,0224 en su corpus y 0,0931 en su mejor referencia; 887 de 6.000 muestras
  analizadas). La calibración B es "no" en todos los brazos.
- **Control solo con partituras (sin prosa):** solo descriptivo. 203 de 6.000 muestras superan los umbrales de coherencia
  (el 3,4 % de las muestras que no son copias). Se entrenó con 3,6 veces menos actualizaciones del optimizador que
  `main1909`, así que la comparación no dice nada sobre lo que aporta la prosa.

**Qué significa esto.** La fase uno es un resultado nulo de un instrumento demasiado débil. Los modelos estaban
subentrenados: cada mejor checkpoint fue el último paso, con la pérdida de validación todavía bajando. Escribieron
música mayormente incoherente. El único efecto respaldado se comporta como ruido, y el proceso falló la tarea de
calibración que tendría que superar antes de que pudiera creerse cualquier resultado positivo principal. Eso no
demuestra que un modelo "no inventará el jazz". Demuestra que esta primera configuración no podía responder la
pregunta. Los veredictos son definitivos para la versión v1.4.2, y v2 no los revisa.

El panel de escucha del protocolo original (criterio S6) no se realizó, por decisión del dueño del proyecto del 23 de
noviembre de 2026. Cada veredicto de la fase uno es el veredicto sin S6.

**Problema conocido.** Una de las 81 indicaciones iniciales de `main1909` del brazo B (los primeros 5 compases de
*Frog Legs Rag* de James Scott, 1906) vino de una edición digital cuyo archivo nombra a un arreglista para la parte de
piano. Los filtros de la fase uno no leían ese campo, y no se sabe si las notas de la edición difieren de la impresión
de 1906. Esa indicación inició 75 de las 6.000 muestras del brazo B (25 por semilla), y la pieza es 1 de las 825 piezas
de prueba de `main1909` usadas en las comparaciones con piezas reservadas. Los resultados, los veredictos y los archivos
congelados no cambian. v2 extiende su filtro de créditos de arreglista a los registros de la fase uno y excluye este registro.

El plan de investigación original y su revisión están en `research/pre1900-music-llm/REPORT.md` y `REVIEW.md`. El
prerregistro de la fase uno es `docs/PREREGISTRATION.md`, congelado en el commit `8add256` el 22 de noviembre de 2026,
antes de que ningún modelo se entrenara con el corpus real.

## v2: un segundo intento rediseñado

v2 se congeló en el commit `4f61394` el 23 de noviembre de 2026, antes de que se entrenara ningún modelo de v2 (incluida
la escalera de tamaños) y antes de que existiera ninguna generación de v2 (`docs/v2/PREREGISTRATION.md`,
`docs/v2/FREEZE.md`). Conserva la carta del proyecto, la fecha de corte, las hipótesis, la estadística y la redacción de
los veredictos de la fase uno. Cambia las partes que hicieron débil el instrumento de la fase uno:

| Observación de la fase uno | Cambio en v2 |
|---|---|
| 30 M de parámetros, 788 pasos, cada mejor checkpoint fue el último paso | cada tamaño de modelo recibe su propio presupuesto de tokens, elegido con enfriamientos ramificados y una regla congelada del 1 % |
| la escalera eligió 30 M porque todos los tamaños recibieron los mismos 206 M de tokens | una escalera de 30 M, 100 M y 250 M de parámetros (500 M solo si gana 250 M) |
| 3 semillas de entrenamiento | 5 semillas de entrenamiento y 5 semillas de referencia |
| baja coherencia (12,8 % en el brazo A frente a 84,7 % de las piezas reales) | una prueba de coherencia del piloto: al menos el 50 % de 500 muestras del piloto deben ser coherentes y no copias, con un remedio declarado de antemano (duplicar el presupuesto y volver a entrenar una vez) |
| un corpus de entrenamiento de 15.044 obras | un corpus más grande (20.314 obras de entrenamiento) de un marco de muestreo ciego al género, que no apunta a ningún estilo |
| la selección del brazo C favorecía piezas de 11 a 31 voces | umbral de coherencia y límite de voces aplicados antes de ordenar por novedad |
| sin panel de escucha | S6-auto: jueces automáticos, validados primero con piezas reales |

v2 también convierte el brazo E en confirmatorio. El brazo E es un ciclo iterado de "generaciones": 10 linajes a lo
largo de 4 generaciones, cada uno comparado con un ciclo de control equivalente y con un linaje de n-gramas. La única
hipótesis principal respaldada de la fase uno (brazo A, H3) es el objetivo de replicación designado. Un resultado
positivo de v2 se informaría como un segundo intento, rediseñado, después de un primero nulo, junto a los veredictos de
la fase uno, nunca en su lugar.

**Enmiendas.** Seis enmiendas fechadas se añaden al texto congelado (`docs/v2/PREREGISTRATION.md`, sección 18;
versión legible por máquina en `docs/v2/amendments.json`):

- A1 (23 nov.): una regla de datos más estrecha, solo de exclusión, una regla de muestreo de fechas y un ajuste del
  brazo E.
- A2 (23 nov.): la declaración del ruido de una sola semilla en la escalera, sin cambio de reglas.
- A3 (24 nov.): el sintetizador de audio del juez 2 se cambió a FluidSynth por un defecto medido.
- A4 (24 nov.): el juez 1 se identifica por su id de modelo resuelto, con una repetición completa si el id cambia.
- A5 (24 nov.): una regla de partición para las obras recién añadidas.
- A6 (25 nov.): fija la versión de datos, los tokenizadores y las listas de indicaciones iniciales. Su único cambio de
  reglas hace más difíciles de superar dos criterios.

Las seis son anteriores a cualquier generación de v2. A2 se escribió mientras se entrenaba la primera ejecución de la
escalera, antes de que ninguna de sus ramas diera resultados.

**Marcas de tiempo públicas.** Dos gists públicos de GitHub registran el SHA-256 de un archivo manifiesto que lista el
SHA-256 de cada archivo congelado del prerregistro. Cómo verificar ambos se explica en `docs/TIMESTAMPS.md`:

- El 24 de noviembre de 2026 a las 07:59:58 UTC, el primer gist registró `docs/FROZEN-HASHES-2026-11-24.txt`
  (`9f795c5a9336eaf6e4033eae6d81534bbf8ed05c1d803e709aa83d8f2ed80ff1`):
  https://gist.github.com/FavioVazquez/76f4537b0f565d0d60ce8fa1c71aa69c. Ese manifiesto cubre los archivos congelados
  de la fase uno, de v2 y del Experimento C tal como estaban en sus commits de congelación. Esos bytes congelados se
  incluyen en `docs/frozen-2026-11-24/`.
- El 26 de noviembre de 2026, el segundo gist registró `docs/FROZEN-HASHES-2026-11-26.txt`, que cubre los archivos
  actuales con sus enmiendas.

El primer gist es anterior a la puntuación de cualquier resultado de v2 o del Experimento C. Para la fase uno, cuyos
resultados llegaron antes, solo muestra que el protocolo no ha cambiado desde esa fecha. Los textos congelados de v2 y
del Experimento C son prefijos exactos, byte a byte, de sus archivos actuales. El de la fase uno difiere en una línea:
su primera enmienda reemplazó el texto provisional "(none yet)" ("ninguna todavía") bajo el encabezado de enmiendas.
Cada enmienda está fechada y publicada con su protocolo.

**Versión 10, los datos de v2.** El corpus de v2 es la versión de datos 10, congelada el 24 de noviembre de 2026 y
fijada por la enmienda 6 (SHA-256 del manifiesto
`9d5b5100230df336cbe562db9c35b0764077b37d8acefb06d0176b7dc795bc0b`; `data/reports/v2/BUILD_REPORT.md`,
`data/build/v2/DATA_REPORT.md`). Parte de la versión de la fase uno y añade obras, excluye registros y corrige algunas
etiquetas y fechas. Ningún registro de la fase uno cambió de partición.

| Experimento | Fase uno (v1.4.2): obras de entrenamiento / validación / prueba | v2 (versión 10): obras de entrenamiento / validación / prueba |
|---|---|---|
| `main1909` | 15.044 / 691 / 825 | 20.314 / 932 / 1.109 |
| `calib1890` | 10.764 / 454 / 585 | 15.778 / 679 / 853 |

Las obras nuevas vienen de PDMX, Mutopia, otras colecciones Humdrum/kern y reconocimiento óptico de música. Filtros
nuevos:

- textos de arreglista y de créditos, avisos de copyright modernos y reorquestaciones, todo contado como versiones
  posteriores;
- reglas de fechas más estrictas: un año de composición entre 1895 y 1909 sin una primera publicación citada ahora
  excluye la obra, y una fecha incierta dentro de una década cuenta como el último año de esa década;
- una regla de partición que impide que versiones de una misma obra queden a ambos lados de la división entre
  entrenamiento y piezas reservadas.

**Auditorías de datos.** La versión pasó por diez ejecuciones y nueve auditorías de fuga independientes, todas el 24 de
noviembre de 2026 (`data/reports/v2/leakage_audits/`, `data/build/v2/LEAKAGE_AUDIT.md`). Las auditorías y las
comprobaciones de indicaciones iniciales de la línea de trabajo de evaluación encontraron:

- créditos de arreglista que se habían pasado por alto;
- una obra fechada por error en 1890;
- reorquestaciones;
- la edición de *Frog Legs Rag*;
- un error en la clave de apellido de la regla de partición, que impedía que "Scott Joplin" coincidiera con "Joplin,
  Scott".

Cada uno se corrigió y la versión se volvió a generar. Según la regla de parada, un hallazgo posterior se declara en
lugar de regenerar la versión, a menos que tenga que ver con fechas o música posteriores a la fecha de corte, y un error
en una regla registrada siempre se corrige. La auditoría final de la versión 10 dice "CLEAN" (limpia: las cinco
comprobaciones pasan, con observaciones menores). Una auditoría posterior del tokenizador encontró tramos de cuatro
compases de voces internas compartidos entre piezas de entrenamiento y piezas reservadas. Se determinó que no son
vínculos según la regla de partición registrada, y se declaran. Como comprobación más estricta, los criterios S2 y S4 de
v2 también deben superarse en las piezas reservadas sin esos tramos compartidos: 966 de 1.109 en `main1909` y 722 de 853
en `calib1890`. Los tokenizadores de v2 (uno por experimento, 16.384 tokens, entrenados solo con su propia partición de
entrenamiento) y las listas de indicaciones iniciales (359 indicaciones) superaron sus auditorías (las de indicaciones,
con observaciones, ninguna un defecto abierto).

**Validación de los jueces.** El panel de escucha se reemplaza por jueces automáticos que leen o escuchan una pieza y
estiman cuándo se escribió. Se probaron con piezas reales, compuestas por personas, antes de juzgar cualquier pieza
generada (`eval/results/s6_gate_v2/`, `eval/v2/PUBLICATION.md`):

- **El juez 1** (un agente que lee partituras con instrucciones congeladas, `.claude/agents/music-judge.md`, modelo
  `claude-opus-5-5`) aprobó en ambos experimentos. Separó las piezas anteriores a 1909 de las piezas de la familia del
  jazz de 1912-1935 con un AUC de 0,989 (`main1909`) y 0,988 (`calib1890`), frente a un umbral de 0,85 (con un límite inferior del
  intervalo de confianza del 95 % de al menos 0,75). Separó los rags y las marchas de 1895-1909 de los rags, el blues y el stride
  posteriores con un AUC de 0,915 y 0,912, frente a un umbral de 0,70 (con un límite inferior por encima de 0,50). En el
  conjunto de calibración separó los rags de las piezas de 1890 y anteriores con un AUC de 0,974.
- **El juez 2** (el modelo de audio MAEST) no aprobó en ninguno de los dos experimentos, así que S6-auto se apoya solo
  en el juez 1.

Los conjuntos de rags son pequeños (8 o 7 frente a 17 piezas, y 7 rags en el conjunto de calibración), así que esas
pruebas tienen poca potencia.

**La escalera.** Antes de las ejecuciones principales, una escalera de tamaños de modelo se entrena con los datos de la
fase uno para elegir el tamaño de modelo y el presupuesto de tokens de v2 con una regla congelada: un tamaño o un
presupuesto mayor gana solo si reduce los bits por byte de validación en al menos un 1 %. Su resultado está en el informe
de v2: 100 M de parámetros con el presupuesto 1x.

## Experimento C: una calibración sobre un cambio de estilo anterior

Un resultado nulo sobre el jazz podría significar que el jazz estaba fuera de alcance, o que esta configuración no puede
ir más allá de su corpus en absoluto. El Experimento C hace la misma pregunta sobre una transición que está muy bien
documentada en partitura. Un modelo entrenado solo con música fechada el 31 de diciembre de 1750 o antes se pone a
prueba para ver si su música se mueve hacia el estilo de 1760-1800, medido con piezas reales reservadas de Mozart,
Haydn, el primer Beethoven y sus contemporáneos.

- **Datos.** El conjunto de entrenamiento son 3.147 registros de la versión v1.4.2. Se admiten obras fechadas solo por la
  muerte de su compositor en 1750 o antes (1.164 registros, Bach el caso principal), lo que se aparta de la regla de
  disponibilidad del experimento principal; el informe del Experimento C incluye una comprobación con fechas de impresión (exploratoria, sin veredicto). Hay
  212 piezas objetivo compuestas entre 1760 y 1800 (107 de ellas de Mozart), y los años 1751-1759 son un margen que no
  pertenece a ningún conjunto.
- **Marcadores.** Se conservaron ocho marcadores del estilo clásico después de que una validación con piezas reales
  mostrara que cada uno separa las piezas objetivo del corpus de entrenamiento: bajo Alberti, acordes quebrados, bajo de
  tambor, estatismo armónico, contraste de acentos melódicos, períodos paralelos, semicadencias y acordes cadenciales de
  seis-cuatro. Un noveno candidato falló y se descartó.
- **Congelación.** El protocolo se congeló en el commit `a208dc7` el 24 de noviembre de 2026, antes de cualquier
  tokenizador, preparación de datos o modelo del Experimento C (`docs/expc/`). Siguieron dos enmiendas fechadas: una
  corrección de redacción, y aclaraciones del análisis con una elección más estricta.
- **Estado.** Sus ejecuciones principales y su análisis son definitivos; el veredicto está arriba y en [la página de
  resultados](RESULTS-v2.es.md).

El Experimento C es una calibración. Su resultado cambia cómo debe leerse el resultado sobre el jazz, nunca la redacción
del veredicto sobre el jazz.

## v2 y Experimento C: resultados

Los veredictos, con la redacción congelada antes de que se entrenara ningún modelo. Las tablas completas, los
criterios y todas las declaraciones están en [la página de resultados](RESULTS-v2.es.md).

- **Experimento principal de v2, brazo A (sin indicación inicial, el brazo central):** "no elevation over its corpus and baselines" (ninguna elevación sobre su corpus y sus referencias). El
  de la fase uno fue "proto-features only" (solo protorrasgos).
- **Experimento principal de v2, brazo B:** "no elevation over its corpus and baselines" (ninguna elevación sobre su corpus y sus referencias); **brazo C:**
  "no elevation over its corpus and baselines" (ninguna elevación sobre su corpus y sus referencias).
- **Calibración de v2 (1890, sin ragtime), brazo A:** "no elevation over its corpus and baselines" (ninguna elevación sobre su corpus y sus referencias). La regla de éxito de la calibración B no se cumple (todos los objetivos de ragtime restantes respaldados, con S3 y S4), así que el proceso no reinventó música de tipo ragtime en el sentido prerregistrado.
- **Objetivo de replicación** (H3, la armonía extendida, brazo A del experimento principal): no respaldada.
- **Experimento C, brazo A:** "proto-Classical features (c_drum_bass)" (rasgos protoclásicos). El Experimento C cambia cómo se lee el
  resultado sobre el jazz, nunca su redacción.

Hasta donde sabemos, este es el primer experimento que entrena un modelo de música solo con música escrita antes de
una fecha de corte y pone a prueba si el modelo se mueve hacia un estilo posterior. En la página de resultados se
cita el trabajo más cercano, hecho con texto.

## En qué punto está ahora

> **Al 2 de diciembre de 2026:** Intentamos construir un modelo de lenguaje que invente el jazz, entrenado solo con música y textos anteriores a 1910. La fase uno, el primer intento, mostró "proto-features only" (solo protorrasgos): subió un rasgo del jazz (acordes más ricos), no lo bastante para contar, y la mayoría de sus piezas no se sostenían (12,8 % coherentes, frente al 84,7 % de las piezas reales reservadas). v2, un segundo intento más grande, escribe música que se sostiene mucho más a menudo (77,3 % coherente en el brazo central; piezas reales reservadas, 85,6 %). Su veredicto, con las palabras fijadas antes de ponerlo en marcha: "no elevation over its corpus and baselines" (ninguna elevación sobre su corpus y sus referencias). Ningún rasgo del jazz subió lo bastante para contar, así que todavía no ha llegado, y su prueba de ragtime de 1890 tampoco pasó. El Experimento C, una calibración con corte en 1750 orientada al estilo clásico, encontró "proto-Classical features (c_drum_bass)" (rasgos protoclásicos: el bajo de tambor): subió un marcador clásico en su brazo central. Se está preparando un tercer intento; antes de ponerlo en marcha, prerregistraremos qué contaría como inventar el jazz. Todas las tablas están en
> [la página de resultados](/writeup/public/RESULTS-v2.es.md).

v2 se ejecutó en este orden:

1. La escalera de tamaños de modelo.
2. Una regla congelada eligió el tamaño de modelo y el presupuesto de tokens.
3. Se entrenó el piloto, se generaron sus muestras y se aplicó la prueba de coherencia del piloto. Su resultado se publicó
   en una línea: superada o no superada, la proporción y el umbral de 0,50.
4. Las ejecuciones principales de v2: 5 semillas cada una para `main1909`, `calib1890` y el control solo con
   partituras.
5. El Experimento C, entrenado en los huecos entre las ejecuciones de v2.

La prueba de coherencia del piloto (etapa 3) se superó: "Pilot coherence gate: PASS. 0.764 of the 500 pilot samples
are coherent and not copies (bar 0.50)." (Prueba de coherencia del piloto: SUPERADA. 0,764 de las 500 muestras del
piloto son coherentes y no son copias (umbral 0,50).) (`eval/v2/PILOT-GATE.md`)

## Lo que viene después

- **Informes de v2.** El informe del brazo E y la comprobación de escala, cada uno cuando sea
  definitivo. Las muestras del piloto y los conjuntos de las primeras generaciones del
  brazo E no se miran hasta que sea definitivo cada informe en el que podrían influir. Las muestras generadas de v2
  llegarán después del lanzamiento, cuando se hayan retirado las muestras que descartó la comprobación de copias y se hayan comparado las líneas de texto de las muestras con el corpus de texto.
- **El artículo,** después de la revisión.

## Cómo lo mantenemos honesto

- **Prerregistro congelado.** Las hipótesis, los detectores, las referencias, la estadística y la redacción de los
  veredictos se fijan y se registran en un commit antes de entrenar los modelos que juzgan. Los cambios se añaden como
  enmiendas fechadas; el texto congelado nunca se edita, y una huella pública registra los archivos congelados.
- **Sin mirar antes de tiempo.** Los detectores y los jueces solo corren sobre generaciones congeladas y registradas con
  hash, y nunca clasifican, filtran ni orientan lo que el modelo produce o con lo que se entrena. Las muestras del piloto de
  v2 nunca se sintetizan ni se escuchan antes de que los informes sean definitivos.
- **Nosotros sabemos la respuesta; el modelo no debe saberla.** No se usan pesos ni tokenizadores preentrenados. Cada
  versión del corpus, tokenizador y conjunto de indicaciones iniciales se audita en busca de cualquier cosa fechada
  después de la fecha de corte.
- **El fracaso es un resultado válido.** Si los modelos solo producen música anterior a 1910, ese es el hallazgo, y se
  informa de la misma manera. El resultado nulo de la fase uno se publica tal como salió.
