---
name: procedural-generation
description: "Diseña generación procedural determinista de mapas, habitaciones, encuentros o recompensas y valida sus invariantes sin interfaz. Usar al crear contenido generado por reglas o semilla."
---

# Procedural Generation

Genera contenido como datos simples y separados de la presentación. El workspace contiene un experimento de generación en `pruebas.py`, pero el mapa jugable actual es fijo.

## Procedimiento

1. Define qué se genera, las invariantes que debe cumplir y qué distribuciones desea el diseño.
2. Centraliza parámetros con nombres, unidades, rangos y justificación; evita probabilidades o dimensiones incrustadas en el algoritmo.
3. Inyecta un generador pseudoaleatorio con semilla. No uses estado aleatorio global ni dependas del orden incidental de iteración.
4. Genera estructuras del dominio (habitaciones, conexiones, objetos) sin salida de terminal ni presentación.
5. Valida cada resultado: conectividad, inicio y salida válidos, rutas alcanzables y orden lógico de llaves/barreras si aplica.
6. Escribe pruebas de propiedades para semillas fijadas y una simulación headless sobre un conjunto de semillas reproducible. Reporta total procesado, fallos y distribución relevante.
7. Conserva una semilla de reproducción al reportar un fallo; el mismo seed y parámetros deben producir el mismo resultado.

## Decisiones de algoritmo

Elige el método según la estructura requerida (por ejemplo, grafo de habitaciones y pasillos para una prisión). No introduzcas ruido, WFC u otras técnicas si no resuelven un requisito actual. La generación debe cumplir primero sus invariantes; el azar no justifica mapas irresolubles.

## Fuente

Adaptación de [procedural-gen](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/tree/main/skills/disciplines/procedural-gen), compatible con Python y neutral respecto al motor. Se omitieron las técnicas de terreno, gráficos y motores externos.
