# Clarent

Métodos clásicos de decisión e ingeniería (análisis de la CIA, doctrina del Ejército de EE. UU., Toyota, Shewhart,
TRIZ soviético) como **comandos que calculan**. Un modelo o una persona propone; un motor determinista puntúa,
valida y rechaza lo que no tiene evidencia. Dentro de los motores no corre ningún modelo.

<video controls muted playsinline preload="metadata" poster="../assets/social-preview.png" width="100%" src="../assets/clarent-demo.mp4"></video>

<sub>Clarent en 48 segundos (en inglés). Cada línea del video sale de este repositorio.</sub>

| Método | Origen | Qué hace |
|---|---|---|
| [`ach`](methods/ach.md) | Heuer, CIA | Ordena causas rivales de un bug por la evidencia que las contradice y elige la siguiente prueba. |
| [`redteam`](methods/redteam.md) | UFMCS, Ejército de EE. UU. | Ataca un diseño o un PR y rechaza los ataques que no citan el texto. |
| [`spc`](methods/spc.md) | Shewhart, Western Electric | Distingue un cambio real en la duración o la tasa de fallos del CI del ruido. |
| [`intent`](methods/intent.md) | ADP 6-0, Ejército de EE. UU. | Delega con propósito y límites, y comprueba que el cambio se quedó dentro. |
| [`rcf`](methods/rcf.md) | Kahneman y Tversky; Flyvbjerg | "¿Cuánto tardará?" desde tu propio historial de PRs, vista externa primero. |
| [`aar`](methods/aar.md) | TC 25-20, Ejército de EE. UU. | Revisión después de la acción con veredictos calculados y ninguna acción sin dueño. |
| [`kt`](methods/kt.md) | Kepner-Tregoe | Especifica un fallo intermitente del CI como ES / NO ES y entrega las distinciones a `ach`. |
| [`triz-matrix`](methods/triz-matrix.md) | Altshuller | Principios inventivos para "mejorar X sin empeorar Y". |

*Experimentales* (solo motor CLI y tests, aún sin skill ni página): `fermi`, estimaciones con intervalo y el factor que domina la dispersión; `brier`, un registro de predicciones sí/no puntuado por calibración.

**¿Sirve?** Medido en bugs y PRs reales, con los fallos incluidos: ver [Evaluación](eval.md). En resumen: `ach`
mantuvo viva la causa real en 10 de 10 bugs pero solo la puso primera en 5; `redteam` nombró el supuesto que
después falló en 3 de 5 PRs; la similitud de `rcf` no aportó nada frente al historial completo.

Empieza por la [guía rápida](quickstart.md).

**Pruébalo sin instalar nada:** el [Playground](playground/index.html?lang=es) ejecuta ACH,
TRIZ, redteam y kt en tu navegador, con los mismos motores Python. Sin backend ni seguimiento.
