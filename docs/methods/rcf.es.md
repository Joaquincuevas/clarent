# rcf — la vista externa antes que la interna

Pronóstico por clase de referencia (Kahneman y Tversky, 1979; Flyvbjerg, 2006): responder "¿cuánto tardará?" con
la distribución de lo que de verdad tardó el trabajo parecido ya terminado, antes de mirar los detalles. Clarent
arma la clase con los PRs fusionados o los merges de tu repositorio, se niega con menos de 10 casos, muestra tu
propia estimación solo después de la vista externa y registra los pronósticos para medir la calibración después.

## Cuándo usarlo
Alguien pide una duración y el repositorio tiene algunos cientos de PRs terminados.

## Cuándo NO usarlo
- Para estimar esfuerzo: las duraciones son tiempo calendario desde que se abre hasta que se fusiona, esperas incluidas.
- En un repositorio joven, o para trabajo distinto de todo lo que ha hecho.
- Esperando que los filtros de similitud afinen el pronóstico: en pytest no lo hicieron (abajo). Empieza por el
  historial completo.
- Para poner plazos a personas.

## Caso real del eval
400 PRs fusionados de pytest; cada uno de los últimos 100 PRs humanos se pronosticó solo con PRs fusionados antes de
que se abriera. Solo el 66% de las duraciones reales quedó bajo el P80 (se esperaba 80%): los pronósticos desde un
historial de solo fusionados son optimistas. La similitud por directorios y tamaño dio lo mismo que usar todos los
PRs anteriores (pinball P50 7,02 contra 7,12 días), así que ahora es opcional. Detalles: [evaluación](../eval.md).

## Pruébalo
```bash
clarent --lang es rcf forecast methods/rcf/examples/history.synthetic.es.json --inside 1
clarent --lang es rcf backtest evals/rcf/pytest/history.json --exclude-author 'app/*'
```
Ficha: [`methods/rcf/CARD.md`](https://github.com/Joaquincuevas/clarent/blob/main/methods/rcf/CARD.md).
