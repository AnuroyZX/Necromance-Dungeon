---
name: core-game-systems
description: "Diseña o modifica sistemas, reglas, mecánicas y arquitectura de Necromancer Dungeon. Usar al proponer una mecánica, fórmula, economía, progresión, simulación o cambio estructural."
---

# Core Game Systems

Reglas obligatorias para todo trabajo de diseño e implementación de sistemas en este proyecto.

## Alcance

Trabaja exclusivamente en diseño de sistemas, mecánicas, reglas, lógica de juego, simulación, arquitectura y pruebas. No diseñes ni implementes arte, gráficos, 3D, shaders, animación visual ni audio.

## Reglas no negociables

1. **Separar dominio y presentación.** Mantén la lógica pura del juego —estado, reglas, cálculos, resolución de acciones y eventos— independiente de terminal, interfaz, motor y entrada/salida. El dominio recibe datos y devuelve resultados; no imprime, lee teclado ni depende de una API gráfica.
2. **No usar números mágicos.** Toda fórmula de daño, economía, probabilidad, coste, temporización o progresión debe nombrar y parametrizar sus variables, incluir unidades, rangos y valores predeterminados documentados, y tener pruebas de límites. Mantén parámetros de diseño separados del algoritmo. Una constante de balance solo puede ser literal si está centralizada en configuración/datos con nombre y justificación.
3. **Elegir patrones con intención.** Usa una máquina de estados cuando existan estados y transiciones explícitos; Command para acciones invocables/reproducibles; Observer/Event Bus para notificar hechos del dominio a consumidores desacoplados. Considera ECS solo si hay suficientes entidades y composición que justifiquen su coste. No introduzcas patrones por moda.
4. **Validar sin interfaz.** Toda mecánica nueva o cambio de regla requiere pruebas unitarias y, cuando haya generación, aleatoriedad, balance o progresión, una simulación headless determinista antes de conectarse a la presentación.
5. **Preservar una fuente de verdad.** El estado del juego pertenece al modelo/dominio. La presentación muestra resultados y traduce entradas a comandos; no duplica reglas.
6. **Cambios pequeños y verificables.** Revisa los módulos y pruebas existentes, define aceptación observable, implementa el cambio mínimo completo y ejecuta las comprobaciones pertinentes.

## Procedimiento

1. Identifica la mecánica, actores, estado, reglas, límites y módulos existentes afectados.
2. Separa hechos del dominio de decisiones de presentación. Dibuja el flujo de datos o estados si hay más de una transición relevante.
3. Especifica parámetros, tipos, unidades, rangos, valores predeterminados y comportamiento en casos límite. Si falta una decisión de diseño importante, pregunta antes de fijarla.
4. Define pruebas observables para el caso normal, límites, entradas inválidas y regresiones. Para azar, inyecta una fuente de aleatoriedad con semilla.
5. Implementa o simula la lógica sin interfaz gráfica. Solo después conecta los resultados a la presentación.
6. Ejecuta las pruebas; informa los resultados y cualquier comportamiento aún no cubierto.

## Criterios de arquitectura de este proyecto

- Python y datos sencillos son suficientes para el prototipo actual; no agregues un motor ni ECS sin una necesidad medida.
- Mantén `main.py` como interfaz/entrada del bucle de juego. Las reglas residen en módulos de dominio como `game_state.py`, `corpse.py` y `prision.py`, o en módulos de dominio nuevos si crece el alcance.
- Usa resultados de acción o eventos del dominio para describir cambios; evita que reglas centrales dependan de `print()` o `input()`.
- La simulación debe poder ejecutarse en tests sin terminal interactiva y con resultados repetibles.

## Fuentes inspiradoras

Esta skill es una adaptación local, no una copia literal. Toma conceptos de los roles de Systems Designer y Gameplay Programmer de [Claude Code Game Studios](https://github.com/donchitos/claude-code-game-studios), la skill engine-neutral [Game AI](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/tree/main/skills/disciplines/game-ai) y las prácticas de [TDD](https://github.com/obra/superpowers/tree/main/skills/test-driven-development) y [debugging sistemático](https://github.com/obra/superpowers/tree/main/skills/systematic-debugging).
