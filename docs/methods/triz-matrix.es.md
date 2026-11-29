# triz-matrix — la matriz de contradicciones de 1973

La matriz de contradicciones de TRIZ de Altshuller con ejemplos de software: dado "mejorar X sin empeorar Y",
devuelve los principios inventivos que la tabla de 1973 lista para esa celda, con la celda inversa y las
recurrencias ordenadas cuando analizas varias contradicciones a la vez. Los nombres ambiguos se rechazan con los
candidatos; nunca se adivinan.

## Cuándo usarlo
Un compromiso de diseño donde cada opción parece empeorar otra cosa, y quieres pistas estructuradas para generar ideas.

## Cuándo NO usarlo
- Para obtener una solución: los principios son pistas, no respuestas.
- Cuando te importa más la procedencia de los datos que las pistas: 29 de las 1 248 celdas están en disputa entre
  transcripciones (ver las notas de licencia de los datos).

## Evaluación
No evaluado. El eval no tiene un caso real para este método; trátalo como generador de ideas.

## Pruébalo
```bash
clarent --lang es triz-matrix lookup latency "Device complexity"
clarent --lang es triz-matrix analyze methods/triz-matrix/examples/search-api.es.json
```
Ficha: [`methods/triz-matrix/CARD.md`](https://github.com/Joaquincuevas/clarent/blob/main/methods/triz-matrix/CARD.md).
