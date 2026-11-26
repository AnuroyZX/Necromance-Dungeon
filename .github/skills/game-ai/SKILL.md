---
name: game-ai
description: "Diseña IA de enemigos o personajes como percepción, decisión y acción desacopladas; FSM, navegación lógica o simulación. Usar al añadir o depurar comportamiento autónomo."
---

# Game AI

Skill engine-neutral adaptada para lógica de juego Python. No hay IA implementada actualmente; aplícala cuando aparezcan actores autónomos.

## Arquitectura

Separa el comportamiento en etapas con datos explícitos:

1. **Percepción:** recopila hechos observables y limitados sobre el mundo; no toma decisiones.
2. **Decisión:** transforma esos hechos en una intención.
3. **Planificación:** si hace falta, produce pasos o destinos lógicos.
4. **Ejecución:** traduce la intención a una acción del dominio.

Usa una FSM para un conjunto pequeño y claro de estados; una FSM jerárquica cuando varios estados comparten transiciones; considera árboles de comportamiento o utilidad solo cuando la complejidad real lo exija. No introduzcas GOAP, ECS ni arquitectura de navegación avanzada por anticipado.

## Procedimiento

1. Lee cómo el mundo representa actores, percepción y acciones.
2. Define datos perceptivos que la IA puede conocer; evita que una decisión lea información oculta directamente.
3. Documenta estados, transiciones, prioridades, temporizadores y parámetros con nombres, unidades y valores justificados.
4. Inyecta estado/azar para que la decisión pueda probarse de forma determinista.
5. Crea escenarios headless para transiciones, información incompleta, objetivos inalcanzables y repetición.
6. Inspecciona registros de estado/decisión en la simulación; no dependas de una vista para detectar errores.

## Riesgos a revisar

- Transiciones que oscilan continuamente en un umbral; define histéresis mediante parámetros documentados.
- Estados que consultan el mundo directamente en vez de consumir una percepción definida.
- Actores que conocen posiciones o hechos que no deberían percibir.
- Objetivos inalcanzables, ciclos sin salida o decisiones que no generan progreso.
- Aleatoriedad global que vuelve imposible reproducir un fallo.

## Fuente

Adaptación del skill engine-neutral [game-ai](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/tree/main/skills/disciplines/game-ai). Se omitieron las dependencias y consejos de motor/renderizado y se conservaron los principios de lógica, FSM, percepción y pruebas.
