---
name: gameplay-programming
description: "Implementa mecánicas y sistemas de gameplay en Python con dominio independiente de la interfaz. Usar al convertir reglas aprobadas en código o corregir lógica de juego."
---

# Gameplay Programming

Implementa las reglas acordadas en código pequeño, legible y verificable. Sigue primero [core-game-systems](../core-game-systems/SKILL.md).

## Procedimiento

1. Inspecciona la estructura, convenciones, reglas existentes y pruebas antes de editar. Respeta las interfaces y decisiones documentadas.
2. Convierte la especificación en datos de entrada, estado del dominio, operación y resultado esperado.
3. Si la mecánica tiene modos o transiciones, representa esos estados y transiciones explícitamente. Modela acciones repetibles como comandos si eso ayuda a probar/reproducirlas.
4. Mantén cálculos y mutaciones en el dominio. Devuelve resultados/eventos; no hagas `print()`, `input()` ni importes módulos de presentación desde la lógica.
5. Centraliza valores de diseño como parámetros con nombres y documentación. No escribas coeficientes de balance directamente dentro de fórmulas.
6. Escribe o actualiza pruebas unitarias y ejecuta la lógica en modo headless. Incluye límites, errores y regresiones.
7. Conecta el resultado a la interfaz solo tras validar el dominio. La interfaz convierte la entrada del usuario en acciones y presenta la respuesta del sistema.

## Límites de responsabilidad

- Implementa mecánicas del jugador, acciones, reglas y sistemas de juego aprobados.
- Coordina el contrato de eventos con consumidores sin apropiarse de sus responsabilidades.
- No añadas interfaz, gráficos, audio, animación, motor, red ni concurrencia como parte de un cambio de mecánica salvo que el requisito y la arquitectura existente lo justifiquen.
- Si una regla está ausente o entra en conflicto con una decisión documentada, informa el conflicto antes de asumir una regla nueva.

## Fuente

Adaptación del rol [Gameplay Programmer](https://github.com/donchitos/claude-code-game-studios/blob/main/.claude/agents/gameplay-programmer.md), traducida a Python y alineada con la arquitectura de texto/headless de este workspace.
