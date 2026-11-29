# spc — ¿cambio real o ruido?

Cartas de control de Shewhart (XmR para duraciones, carta p para tasas de fallo) con las reglas de Western
Electric nombradas por su definición: un punto más allá de 3 sigma, 2 de 3 más allá de 2 sigma, 4 de 5 más allá de
1 sigma, una racha de N de un mismo lado. Cada señal trae las corridas donde empezó y el rango de commits candidatos.

## Cuándo usarlo
"El CI se puso lento" o "subieron los tests intermitentes", y tienes algunas decenas de corridas o días comparables.

## Cuándo NO usarlo
- Para encontrar la causa: acota la ventana (58 commits en el caso real de abajo), no nombra el commit.
- Con menos de unos 20 puntos, o con una serie que mezcla cosas distintas (todos los jobs, distintos runners).
- Como alerta con las cuatro reglas sobre duraciones crudas: con ruido puro, el 49% de las series de 50 puntos da
  al menos una señal. Usa `--rules beyond-3sigma,run --window 5` (lo que usa la GitHub Action) y trata como débiles
  las señales de 1 y 2 sigma.

## Caso real del eval
228 corridas exitosas del `test.yml` de pytest en `main`. Con ventanas de 5, una señal: una baja sostenida de unos
4 minutos, completada en la ventana que contiene la primera corrida tras pytest#15255 (que eliminó trabajo
cuadrático al crear directorios temporales). Mediana 15,5 → 13,4 min. Causa plausible, no probada.
Detalles: [evaluación](../eval.md).

## Pruébalo
```bash
clarent --lang es spc chart --gh-json methods/spc/examples/gh-pytest-main-runs.json --window 5
clarent --lang es spc chart methods/spc/examples/flaky-rate.es.json --baseline 20
clarent --lang es spc falsealarm --length 50
```
Ficha: [`methods/spc/CARD.md`](https://github.com/Joaquincuevas/clarent/blob/main/methods/spc/CARD.md).
