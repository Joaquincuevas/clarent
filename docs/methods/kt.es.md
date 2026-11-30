# kt — dónde falla, y dónde podría fallar pero no

Análisis de Problemas de Kepner-Tregoe sobre una tabla de corridas o jobs del CI: QUÉ, DÓNDE, CUÁNDO y MAGNITUD
como ES frente a NO ES. Cada valor de cada dimensión se compara con el resto (test exacto de Fisher, corrección de
Holm); los valores con pocas filas se rechazan. Con una columna de tiempo también lista los cambios entre el último
éxito y el primer fallo.

## Cuándo usarlo
"Falla a veces" y tienes una tabla de corridas con sus dimensiones (sistema, python, shard, imagen del runner, job).

## Cuándo NO usarlo
- Para nombrar la causa: una distinción es una pista; los valores que viajan juntos no se pueden separar.
- Cuando falla en todas partes (no hay lado NO ES), o con un puñado de fallos.

## Caso real del eval
642 resultados de jobs del `test.yml` de pytest en `main`. Falla 48/54 en dos corridas, 0/588 en el resto; no es
específico del sistema ni de python. 6 de 30 commits caen en la ventana, entre ellos pytest#14210, que el arreglo
nombra como causa. KT no puede distinguirlo de los otros cinco. Detalles: [evaluación](../eval.md).

## Pruébalo
```bash
clarent kt --lang es analyze methods/kt/examples/flaky-shard.es.json --outcome fallo --time inicio --changes methods/kt/examples/changes.es.json
clarent kt to-ach methods/kt/examples/flaky-shard.csv --outcome failed --time started --out ach.json
clarent ach score ach.json
```
Ficha: [`methods/kt/CARD.md`](https://github.com/Joaquincuevas/clarent/blob/main/methods/kt/CARD.md).
