# redteam — atacar un diseño o un PR

Red teaming según el *Red Team Handbook* de UFMCS (Ejército de EE. UU., 2011), con un catálogo fijo de seis clases
de ataque (supuestos clave, modos de falla, abuso, escala, dependencia, reversibilidad). Un modelo propone supuestos
y ataques, cada uno citando el texto en que se apoya; el motor **rechaza** todo ataque cuya cita no esté en el
objetivo o cuya evidencia no exista, arma una matriz de supuestos y ordena los ataques por impacto × plausibilidad.

## Cuándo usarlo
Antes de aprobar un documento de diseño, un ADR o un PR cuya falla saldría cara.

## Cuándo NO usarlo
- Para decidir si un ataque es *correcto*: el motor prueba que está anclado, no que tenga razón.
- Para regresiones de rendimiento o diferencias entre intérpretes: en el eval ningún ataque cubrió una lentitud
  de 1000x en la serialización (pydantic) ni un bug exclusivo de PyPy (pytest).
- En cambios triviales: seis clases de ataque sobre una errata es ruido.

## Caso real del eval
Cinco PRs fusionados que después necesitaron un arreglo o un cambio de documentación. En dos (`wait_closed()` de
CPython, el análisis de código muerto de webpack) la falla que ocurrió fue el ataque número 1; en axios se encontró
pero quedó 5.º de 6; dos se pasaron por alto. Antes de v0.2, tres de los cinco archivos escritos por el modelo se
rechazaban por no tener ids de ataque; ahora el motor los numera. Detalles: [evaluación](../eval.md).

## Pruébalo
```bash
clarent --lang es redteam check methods/redteam/examples/design-doc/findings.es.json
clarent --lang es redteam catalog
```
Ficha: [`methods/redteam/CARD.md`](https://github.com/Joaquincuevas/clarent/blob/main/methods/redteam/CARD.md).
