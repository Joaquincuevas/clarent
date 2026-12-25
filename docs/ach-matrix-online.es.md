---
title: "Matriz ACH en línea: Análisis de Hipótesis Competidoras en tu navegador"
description: Construye y puntúa una matriz de Análisis de Hipótesis Competidoras (ACH) en tu navegador. Sin cuenta ni subida de datos; comparte la matriz por enlace o exporta a CSV y Markdown.
---

# Matriz ACH en línea

Construye una matriz de Análisis de Hipótesis Competidoras en tu navegador. Sin cuenta ni subida de datos: el motor de puntuación se ejecuta en tu pestaña y puedes enviar la matriz a un colega como enlace.

<p><a class="md-button md-button--primary" href="../../playground/?lang=es&amp;method=ach&amp;start=blank">Empezar una matriz en blanco</a></p>

1. Lista las explicaciones rivales. La tabla en blanco trae espacio para cuatro; el mínimo son dos. Marca una como «otra causa» para representar todo lo demás.
2. Añade cada evidencia y de dónde viene. Una observación sin fuente cuenta igual, con una advertencia. Una prueba que aún no haces va como «prueba propuesta» y no se puntúa.
3. Valora cada evidencia contra todas las hipótesis, una fila por vez, desde `CC` (muy consistente) hasta `II` (muy inconsistente). Una celda vacía cuenta como neutral.
4. Lee el orden: lidera la hipótesis con menos evidencia inconsistente. «Otra causa» nunca lidera.

A diferencia de una hoja de cálculo, también te dice si cambia el líder al quitar cualquier evidencia, y cuál de tus pruebas propuestas hacer primero.

**Lo que no hace:** la puntuación es un orden de inconsistencias, no una probabilidad. En diez bugs reales ya resueltos ([evaluación](eval.md)), la causa real seguía viva en los diez y lideró (sola o empatada) en cinco.

**Método:** Richards J. Heuer Jr., *Psychology of Intelligence Analysis* (CIA, 1999). Los pesos numéricos y la regla de dos contradicciones para refutar son decisiones propias de Clarent. Ver también la [página del método ACH](methods/ach.md).

## Ejemplo resuelto (inventado)

*Pregunta:* ¿por qué tres entregas de panadería de los viernes llegaron una hora tarde este mes?

Esta matriz pequeña e inventada compara cuatro explicaciones (obras en la carretera, precalentado del horno, entrega de la llave del muelle y «otra causa») frente a cuatro observaciones citadas y una prueba propuesta. Las obras (`H1`) y el horno (`H2`) quedan refutadas por dos observaciones contradictorias cada una; la llave del muelle (`H3`) lidera con cero inconsistencia y `E5` se recomienda como siguiente prueba.

[Abrir este ejemplo resuelto en el playground](../../playground/?lang=es#ach=v1.tVTNahsxEH6VQacWXHAcu5TtoYfUtIHiBnosoYxXE6-CVlL0s-QHP0yOOeTUByh0X6yjtddeQ1pKSU-r1Wq_0fczcyeiippEIeYmelphgIheto-80DZAo8gbCvCCLql22oIyDZmI0r4UI3GVKERlDf_-88eZ9XCV2gdgnADUw0kChwYleQbNb0NYrfmMtwaSQaisx646AcMS1BTecZHqxtlYUaAgiq93Qkmu9vGIP0S6jrz-xEXs0mOuCRqhRO8pEmPxg7ex271IfmUNxc0V-PD4dTEei_WoR5zsEecanKcS9YYp_6Hz5YyFQIAd5pDFAOR4eK1eg01F5ooNdVh1Iiaer6fIMKKG0hqZymj9AGu6x_rMNZlXCsh7Jcay-oZaiyL6ROvzkaBGSTIl7QWaHwg0YB9Qq_Y7zGZQK7NVO3PpTOttuQGdaGWhVL5Mmo8jNKRtqSRKMNbXqBne0wWjM0MVorfw4ezLaIdw9CpLESLGxLYJuwzkG5L5-p6kWiqt4g1_qNSq6qA0Ndgx2G1hVGbFP99ltwtxesqb7FIhTvLiuF9MebEQ651u88nvo-ETKzAFTjLddrFjl1X7YIBN6W9-_PYgoUcsxiTnMTU5CMHRJUrcsV9aTbF9NOypUaVy7CULGn17f6FK-98kWPQSLJ6U4DCGzquautYycheAfaZx0w6zYjIe6jAZgVR0m2OSIguCJnLUe95Oo1Gc6I5tyjAZcNvoz8170dM-_TPt6UEL73oKsmueOXMInPVxM4l49WRXDqOwt1nF9r7M8ymPsx5jlIfI9M1fsa35JdX_yvfk6ajP9oTfcy59N0Z7Rhxul-ezzQOmdybTc6zFtartoN23TYydJNWWZ07KIOpDms5bZ8Mzm3pI8nz9Cw)

![Editor de matriz ACH en el playground mostrando el ejemplo inventado de entregas tardías los viernes con cuatro hipótesis H1 a H4, cinco filas de evidencia E1 a E5 y valoraciones codificadas por color](assets/ach-matrix-online.png)
