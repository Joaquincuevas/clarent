# Evaluación

¿Ayuda un método en problemas reales ya resueltos? Todo se puede volver a correr: `python evals/run.py` (sin red,
determinista). Resultados completos, con lo que no funcionó y lo que cambió tras la primera corrida:
[`evals/RESULTS.md`](https://github.com/Joaquincuevas/clarent/blob/main/evals/RESULTS.md).

**El protocolo en un párrafo.** En cada bug cerrado, el hilo del issue se corta justo antes de que alguien encontrara
la causa real. Un modelo (`claude -p`, sin herramientas) escribe la matriz ACH solo con ese texto; los findings de
red team se escriben solo con la descripción y el diff del PR. Después, el autor anota qué hipótesis o ataques
coinciden con lo que de verdad pasó, con una razón escrita para cada uno. Un modelo, una corrida por caso, diez
bugs y cinco PRs: anécdotas con números, no un benchmark.

| | antes de los cambios de v0.2 | después |
|---|:-:|:-:|
| ach: la causa real está entre las hipótesis | 10/10 | 10/10 |
| ach: la causa real lidera (sola o empatada) | 5/10 | 5/10 |
| ach: la causa real sigue viva | 7/10 | **10/10** |
| ach: la prueba recomendada separa la causa real de su mejor rival | 7/10 | **9/10** |
| redteam: el motor acepta el archivo de findings | 2/5 | **5/5** |
| redteam: un ataque aceptado nombra el supuesto que después falló | 2/5 | 3/5 |

Los otros métodos, con un caso real cada uno:

- **spc** en el CI de pytest: una señal, en la ventana de la primera corrida tras un PR que eliminó trabajo
  cuadrático (mediana 15,5 → 13,4 min). Con ruido sintético, el 49% de las series de 50 puntos da alarma con las
  cuatro reglas.
- **rcf** en 400 PRs de pytest: pronósticos optimistas (66% bajo el P80); la similitud no aportó nada frente al
  historial completo.
- **intent** con un subagente real: bloqueado una vez por un archivo prohibido, que el subagente luego borró.
- **kt** en el CI de pytest (642 resultados de jobs): las 2 corridas que fallan, no específico del sistema ni de
  python; el PR culpable está entre los 6 de 30 commits de la ventana y KT no puede distinguirlo de los otros cinco.
- **aar** sobre la fuga de axios 1.15.1: veredictos e intervalos calculados; el primer borrador se rechazó por una
  causa faltante.

Lo que esto no puede mostrar: que los agentes arreglen más bugs con Clarent, o que los equipos decidan mejor. No se
afirma nada de eso.
