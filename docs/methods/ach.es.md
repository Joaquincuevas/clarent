# ach — Análisis de Hipótesis Competidoras

El método de Heuer (*Psychology of Intelligence Analysis*, CIA, 1999) aplicado a la depuración: listar causas
rivales, calificar cada evidencia contra todas y puntuar solo la *inconsistencia*, porque la evidencia consistente
suele encajar con varias causas a la vez. El motor ordena las causas, marca la evidencia que no discrimina, mide
qué tan frágil es la conclusión y recomienda la prueba que mejor separa a las líderes.

## Cuándo usarlo
Un bug, test intermitente o incidente con varias causas plausibles, cuando corres el riesgo de arreglar la primera
que se te ocurre.

## Cuándo NO usarlo
- La causa ya se conoce o la reproducción apunta a una línea: ACH agrega papeleo, no comprensión.
- No puedes ejecutar nada: calificaciones sin observaciones son opiniones con puntaje.
- Necesitas rapidez más que rigor y hay alguien que conoce el código: en el eval, los mantenedores llegaron a la
  causa en un comentario donde las pruebas simuladas de ACH necesitaron dos o tres.

## Caso real del eval
Diez bugs cerrados (numpy, webpack, axios, jest, pytest, CPython, pydantic). Un modelo escribió cada matriz a
ciegas con el hilo tal como estaba antes de encontrar la causa. La causa real estaba entre las hipótesis en 10/10
y, tras los cambios de v0.2, seguía viva en 10/10 (7/10 antes: una sola observación pesada la "refutaba"). Solo
quedó primera en 5/10, y la mayoría de las pruebas propuestas no rompía el empate de arriba.
Detalles: [evaluación](../eval.md).

## Pruébalo
Úsalo en tu navegador sin instalar nada: [Matriz ACH en línea](../ach-matrix-online.md).

```bash
clarent --lang es ach score methods/ach/examples/flaky-test.es.json
clarent --lang es ach next  methods/ach/examples/flaky-test.es.json
```
Ficha: [`methods/ach/CARD.md`](https://github.com/Joaquincuevas/clarent/blob/main/methods/ach/CARD.md).
