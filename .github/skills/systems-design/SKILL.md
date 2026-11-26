---
name: systems-design
description: "Formaliza reglas de juego, fórmulas, balance, economía, progresión y simulaciones. Usar antes de implementar o ajustar una mecánica con parámetros o interacciones."
---

# Systems Design

Diseña sistemas de juego medibles antes de convertirlos en código. Mantén el alcance en reglas, datos y balance; no decidas presentación visual, narrativa ni implementación de interfaz.

## Flujo de trabajo

1. Lee el diseño existente, las reglas implementadas y las pruebas relacionadas. Identifica qué debe permanecer compatible.
2. Define objetivo de diseño, actores, entradas, estado, salidas, interacciones y casos límite.
3. Para cada fórmula, documenta nombre, expresión, variables, tipo, unidad, rango permitido, valor predeterminado y significado. Calcula el rango de salida con combinaciones límite y señala resultados negativos, desbordes o estados inalcanzables.
4. Para economía/progresión, mapea fuentes, sumideros, costes, recompensas, acumulación y frecuencia. Simula recorridos representativos y extremos; señala inflación, bloqueos y estrategias dominantes.
5. Separa parámetros de ajuste de las reglas. Cada coeficiente debe ser dato nombrado, con una razón de diseño y pruebas que cubran límites.
6. Devuelve una especificación breve con reglas, ejemplos calculados, edge cases, preguntas pendientes y criterios de aceptación automatizables.

## Validación

- Comprueba cada fórmula con valores mínimos y máximos, más una combinación típica.
- Comprueba estados iniciales, estados terminales, transición inválida y cambios repetidos.
- Si el sistema acumula recursos o progresa con el tiempo, ejecuta una simulación headless usando parámetros y semillas fijados; resume métricas y supuestos.
- Presenta conflictos de balance y alternativas con sus consecuencias. No cambies una decisión de diseño aceptada silenciosamente.

## Límites

- No inventes coeficientes o reglas que no estén en el brief. Si se necesitan defaults provisionales, identifícalos como tales y centralízalos.
- No implementes interfaz, gráficos, audio ni contenido narrativo.
- No declares una mecánica balanceada sin mostrar cómo se validó.

## Fuente

Adaptación del rol [Systems Designer](https://github.com/donchitos/claude-code-game-studios/blob/main/.claude/agents/systems-designer.md). Se amplió el enfoque de balance hacia economía y progresión aplicable al proyecto.
