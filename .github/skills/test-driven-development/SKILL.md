---
name: test-driven-development
description: "Aplica TDD para cualquier mecánica, cambio de reglas o corrección de gameplay: prueba fallida, implementación mínima y refactorización segura."
---

# Test-Driven Development para Mecánicas

Aplica el ciclo **Rojo → Verde → Refactor** antes de integrar lógica nueva a la interfaz. La lógica debe poder probarse sin motor ni interacción gráfica.

## Ciclo

1. **Rojo:** formula un comportamiento observable y escribe una prueba pequeña que falle por la razón esperada. Ejecuta la prueba y confirma el fallo.
2. **Verde:** implementa el mínimo código de dominio para satisfacerla. Ejecuta la prueba y confirma que pasa.
3. **Refactor:** mejora nombres y estructura sin alterar el comportamiento. Vuelve a ejecutar las pruebas pertinentes.
4. Repite por cada regla relevante y añade pruebas de límites, inválidos e interacciones.

## Reglas para pruebas de juego

- Prueba entradas y resultados del dominio; no asserts de salida impresa como sustituto de probar reglas.
- Inyecta dependencias, reloj y fuente aleatoria para hacer repetible la simulación.
- Fija fórmulas y parámetros en datos/configuración y prueba sus límites.
- Si una mecánica depende de una secuencia, prueba la transición completa y los estados finales.
- Para economía, probabilidades, progreso o generación, añade pruebas de propiedades o simulaciones headless con criterios explícitos.
- Mantén cada prueba independiente, rápida y determinista. No alteres producción para que una prueba pase sin demostrar la regla solicitada.

## Condición de integración

No conectes la mecánica a la presentación hasta que las pruebas del dominio cubran aceptación y límites acordados. Ejecuta también la suite previa que proteja comportamientos existentes.

## Fuente

Adaptación de [test-driven-development](https://github.com/obra/superpowers/tree/main/skills/test-driven-development), restringida a gameplay y pruebas sin interfaz gráfica.
