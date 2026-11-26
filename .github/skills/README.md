# Skills de agentes del proyecto

Las skills de esta carpeta siguen el estándar `SKILL.md` de VS Code Copilot. Las skills de diseño de juego se centran en sistemas y lógica; las skills de interfaz se usan para la futura UI/TUI. Revisa el alcance y las dependencias de cada skill antes de aplicarla.

## Sistemas y lógica de juego

| Skill | Aplicación |
|---|---|
| [core-game-systems](./core-game-systems/SKILL.md) | Contrato obligatorio de arquitectura y validación específico del proyecto |
| [systems-design](./systems-design/SKILL.md) | Formalización de una mecánica: fórmulas, balance, economía y progresión antes de implementarla |
| [combat-design](./combat-design/SKILL.md) | Diseño y validación de mecánicas de combate |
| [gameplay-programming](./gameplay-programming/SKILL.md) | Implementación de mecánicas en Python |
| [game-ai](./game-ai/SKILL.md) | Percepción, decisiones y comportamiento autónomo |
| [procedural-generation](./procedural-generation/SKILL.md) | Mapas/contenido generados por reglas y semilla |
| [test-driven-development](./test-driven-development/SKILL.md) | Ciclo de pruebas para mecánicas |
| [systematic-debugging](./systematic-debugging/SKILL.md) | Búsqueda de causa raíz en lógica/simulación |

## Interfaz y movimiento

| Skill | Aplicación |
|---|---|
| [frontend-design](./frontend-design/SKILL.md) | Dirección visual distintiva: identidad, tipografía, paleta y composición |
| [ui-craft](./ui-craft/SKILL.md) | Construcción, refinamiento y auditoría de componentes, pantallas y accesibilidad |
| [animate](./animate/SKILL.md) | Crear e implementar una animación concreta desde su intención hasta su salida |
| [review-animations](./review-animations/SKILL.md) | Auditar motion existente y señalar problemas de calidad o comportamiento |
| [ui-animation](./ui-animation/SKILL.md) | Motion técnico: gestos, springs, medición, ajuste de curvas y análisis de grabaciones |
| [tui-design](./tui-design/SKILL.md) | Diseño de interfaces de terminal |

Las skills externas se instalaron desde sus repositorios originales y se conservaron sus archivos auxiliares y avisos de licencia incluidos. Consulta [fuentes y licencias](./SOURCES.md).

### Cómo elegir entre skills cercanas

- Usa `core-game-systems` como regla permanente del proyecto; usa `systems-design` cuando toque formalizar o balancear una mecánica concreta. Se complementan: la segunda no sustituye el contrato arquitectónico de la primera.
- Usa `frontend-design` para decidir la dirección visual de una interfaz y `ui-craft` para construirla, refinarla o auditarla.
- Usa `animate` al crear una animación puntual, `review-animations` al revisar motion ya implementado y `ui-animation` para análisis o medición técnica del movimiento. Elige la tarea específica y no cargues las tres automáticamente.
- Para la interfaz textual actual del juego, `tui-design` es la skill principal; las skills frontend y de motion aplican si el proyecto adopta una interfaz gráfica o animada.
