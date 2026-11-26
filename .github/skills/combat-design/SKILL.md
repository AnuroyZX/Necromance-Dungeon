---
name: combat-design
description: "Diseña y revisa sistemas de combate como reglas, estados, fórmulas, costes, efectos y pruebas. Usar al planear o balancear cualquier mecánica de combate."
---

# Combat Design

Especifica el combate como un sistema de reglas reproducible e independiente de su presentación. Este proyecto aún no implementa combate; usa esta skill para diseñar el dominio y su validación antes de añadirlo.

## Diseño

1. Define la intención de la mecánica, actores, recursos relevantes, acciones posibles y condiciones de victoria/derrota.
2. Expresa el flujo como una máquina de estados o una secuencia de comandos: precondición, resolución, coste, cambio de estado y resultado.
3. Documenta fórmulas con variables nombradas, unidades, rangos y casos límite; mantén todos los coeficientes configurables y justificados.
4. Especifica interacciones y prioridades entre efectos, interrupciones, estados alterados, muerte y acciones simultáneas. Aclara qué ocurre en empate, cancelación o repetición.
5. Define eventos de dominio neutrales (por ejemplo, ataque iniciado, daño aplicado, actor derrotado). No describas cómo se representan visual o sonoramente.
6. Propón criterios de aceptación y pruebas para casos típicos, extremos y degenerados. Incluye una simulación headless cuando el balance dependa de múltiples turnos o probabilidades.

## Revisión

- Calcula resultados de las fórmulas en extremos y ejemplos representativos.
- Comprueba que cada transición tiene origen, condición y destino definidos.
- Busca acciones sin coste, bucles de estados, acumulación ilimitada, turnos bloqueados y resultados no deterministas no controlados.
- Presenta hallazgos con evidencia y alternativas; deja explícitas las decisiones de diseño que requieren aprobación.

## Límites

Solo cubre reglas, datos, arquitectura de mecánicas y validación. Excluye animación, efectos visuales, interfaz, gráficos, arte, shaders y audio.

## Fuente

Adaptación de la skill [team-combat](https://github.com/donchitos/claude-code-game-studios/blob/main/.claude/skills/team-combat/SKILL.md), reducida a diseño, lógica y validación de combate. El repositorio fuente no expone un archivo de rol independiente llamado Combat Designer; se excluyeron los roles y etapas de arte, sonido e interfaz.
