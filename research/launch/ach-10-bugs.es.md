# Qué pasó cuando apliqué el ACH de la CIA a 10 bugs reales

*Borrador, no publicado. Cada número sale de `python evals/run.py` en el repositorio de Clarent; los casos,
entradas y salidas están en `evals/`.*

Richards Heuer escribió *Psychology of Intelligence Analysis* para los analistas de la CIA en 1999. Su capítulo
ocho, el Análisis de Hipótesis Competidoras (ACH), es un procedimiento contra una falla que todo desarrollador
conoce: encuentras una causa plausible, dejas de buscar y arreglas lo que no era. ACH te obliga a listar primero
las hipótesis rivales, calificar cada evidencia contra todas y contar solo la evidencia que *contradice* una
hipótesis, porque la evidencia que calza con una causa suele calzar con tres.

Construí un motor determinista pequeño para eso (`clarent ach`): sin modelo dentro, solo la aritmética de la
matriz, una prueba de fragilidad y una recomendación de la siguiente prueba. Después quise saber si sirve de algo
en bugs que no fueron inventados para que se viera bien.

## El montaje

Elegí diez bugs cerrados de repositorios públicos cuyo hilo discutió más de una causa y terminó en un arreglo:
numpy, webpack, axios, jest, pytest (dos), CPython (dos) y pydantic (dos). En cada uno fijé un *corte*: el momento
justo antes de que alguien del hilo encontrara la causa real. Un script copió el issue y todos los comentarios
anteriores al corte, textuales.

Después me saqué de la parte que podía sesgar. Un modelo (`claude -p`, sin herramientas, sin red, sin
configuración) recibió solo la skill de ACH y ese texto previo al corte, y escribió la matriz: hipótesis,
observaciones citadas al comentario del que salían y pruebas propuestas con lo que predice cada hipótesis. Nunca
vio el resto del hilo ni el arreglo. Solo después marqué cuáles de sus hipótesis coincidían con lo que de verdad
pasó, dejando escrito el porqué de cada una.

Eso deja sesgo en dos lugares, ambos documentados: yo elegí los casos y los cortes, y yo juzgué las
coincidencias. Un modelo, una corrida por caso. Diez anécdotas con números, no un benchmark.

## La primera corrida

| | |
|---|:-:|
| La causa real está entre las hipótesis | 10/10 |
| La causa real lidera (sola o empatada) | 5/10 |
| La causa real sigue viva (no "refutada") | 7/10 |
| La prueba recomendada separa la causa real de su mejor rival | 7/10 |

La primera línea es la buena noticia, con una advertencia: en varios hilos alguien ya había *sugerido* la causa
correcta antes del corte, así que un lector cuidadoso también la habría listado. La disciplina de ACH de escribir
todo no inventa causas; las mantiene sobre la mesa.

La tercera línea es la mala noticia, y fue culpa del motor.

## Tres bugs en mi motor, encontrados por bugs reales

**Una sola observación pesada podía "refutar" la verdad.** En CPython #115634, jest #15712 y numpy #30816, la causa
real quedó *refutada*. Cada vez, una sola observación calificada en su contra, con credibilidad y relevancia altas,
la empujó por sobre el umbral por sí sola. En jest la observación era "`yarn jest` funciona y `npx jest` no": el
modelo la leyó como evidencia contra un bug del resolvedor, cuando ese bug era justamente la razón de la
diferencia. Una observación mal leída no debería terminar con una hipótesis. Heuer advierte contra eso; mi umbral
lo ignoraba. Ahora refutar exige al menos dos observaciones contradictorias; con una, la hipótesis queda
*disputada* y el informe nombra la observación a revisar.

**Las predicciones se puntuaban como hechos.** En numpy, el modelo escribió cinco pruebas propuestas sin el campo
`status`. Mi parser ponía "observed" por defecto, así que las *predicciones* de esas pruebas se puntuaron como cosas
ocurridas, y una de ellas, junto con una observación mal leída, enterró la causa real. Ahora un elemento sin estado y sin cita es una prueba propuesta,
con advertencia.

**Las pruebas recomendadas rompían los empates equivocados.** ACH ordena las pruebas según cuánto separan las
hipótesis vivas. Pero cuando tres hipótesis empatan arriba, una prueba que separa la cuarta de la quinta no cambia
nada. Ahora van primero las pruebas que separan a las líderes, y el informe avisa cuando ninguna prueba propuesta
puede romper el empate, con una pregunta: *¿qué observaría si A fuera cierta y B falsa?*

Tras esos tres cambios, con las mismas entradas congeladas:

| | antes | después |
|---|:-:|:-:|
| Sigue viva | 7/10 | 10/10 |
| La prueba recomendada separa la causa real de su mejor rival | 7/10 | 9/10 |
| Lidera | 5/10 | 5/10 |

## Lo que no mejoró

**ACH no fue más rápido que quienes conocían el código.** Simulé correr las pruebas recomendadas en orden,
tomando como resultado de cada una lo que predecía la causa real, hasta que solo lideraran hipótesis verdaderas.
En los dos bugs de CPython un mantenedor llegó a la causa un comentario después del corte; la simulación necesitó
dos o tres pruebas. En cinco de diez casos las pruebas simuladas nunca aislaron la causa: servían para eliminar
hipótesis débiles y no para separar las fuertes.

**Un aparente éxito era un artefacto.** En numpy, la simulación llegó a la verdad en una prueba, contra 44
comentarios del hilo real. Se ve muy bien y no es real: el modelo predijo que la causa verdadera *no* dependería del
tipo de núcleo de la CPU, la simulación tomó esa predicción como resultado, y en el hilo real la misma prueba mostró
lo contrario. El hilo real fue largo porque el primer arreglo estaba equivocado y el bug resultó ser una
interacción con el compilador dentro de OpenBLAS. Nada en la matriz habría encontrado eso.

**El caso de control no hizo nada.** En axios #10780 quien reportó escribió la causa raíz en el propio issue. ACH no
pudo separarla de otras dos historias de sincronización, porque nada en el issue las contradecía.

## Lo que me llevo

ACH, como herramienta, es una lista de control que mantiene la causa real sobre la mesa. En estos diez bugs no la
perdió ni una vez desde que el motor dejó de refutar con una sola observación. No es una forma de encontrar la
causa más rápido que alguien que conoce el código, y su parte más débil son las pruebas que propone un modelo, que
casi siempre separan las hipótesis que no importan. El motor ahora lo dice; saber si un mejor prompt de la skill lo
arregla requiere otra corrida, que no he hecho.

Los otros métodos del mismo eval tuvieron sus propias sorpresas. El filtro de similitud de mi pronosticador por
clase de referencia resultó no aportar nada frente a usar todo el historial de PRs, y mi motor de red team rechazó
tres de cinco archivos escritos por el modelo porque este omitió un campo id. Ambas cosas están en
`evals/RESULTS.md` con el resto.

Si quieres discutir un juicio, cada caso tiene un `case.json` con el corte, la verdad, el arreglo y la razón de cada
coincidencia. Para eso se publica.
