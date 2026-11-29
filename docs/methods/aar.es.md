# aar — Revisión después de la acción

Las cuatro preguntas de TC 25-20 (Ejército de EE. UU., 1993): qué debía ocurrir, qué ocurrió, por qué hubo
diferencias, qué sostener y qué mejorar. Clarent arma una línea de tiempo desde git, el CI y un archivo de
incidente, calcula un veredicto (cumplida, incumplida, superada) para cada expectativa con métrica, y rechaza una
revisión donde un incumplimiento no tiene causa, una causa no tiene evidencia o una acción no tiene dueño, fecha o
verificación. Advierte cuando una causa nombra a una persona.

## Cuándo usarlo
Después de un despliegue, una migración, un incidente o un sprint que importe lo suficiente como para cambiar la
forma de trabajar.

## Cuándo NO usarlo
- Para buscar culpables. TC 25-20: "An AAR is not a critique."
- Cuando no se escribió nada antes y nada se puede medir: todo sale "sin evaluar".
- Como reemplazo de la conversación: el método depende de un facilitador y de franqueza, que ningún archivo da.

## Caso real del eval
La fuga de listeners en conexiones keep-alive de axios 1.15.1, reconstruida desde fuentes públicas (no es la
revisión del propio equipo de axios). El motor calculó la expectativa incumplida (5001 listeners tras 5000
peticiones, contra "constante") y los intervalos (26 h para detectar, 49 h para resolver), rechazó el primer
borrador porque una fortaleza no planeada no tenía causa, y `followup` marcó un arreglo dado por hecho cuya
verificación nunca se confirmó. Detalles: [evaluación](../eval.md).

## Pruébalo
```bash
clarent --lang es aar report evals/aar/axios-10576/aar.json
clarent --lang es aar validate methods/aar/examples/release.es.json
```
Ficha: [`methods/aar/CARD.md`](https://github.com/Joaquincuevas/clarent/blob/main/methods/aar/CARD.md).
