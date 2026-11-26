# Necromancer Dungeon

**Necromancer Dungeon** es un juego de exploración en Python. El jugador es un nigromante encerrado en una prisión: no percibe el entorno directamente y depende de los sentidos del cadáver que controla para explorar y encontrar una salida. La interfaz actual es una aplicación de escritorio con PySide6.

## Idea principal

Cada cadáver ofrece una percepción y unas capacidades distintas:

| Cadáver | Percepción | Atributos | Ventaja en el prototipo |
|---|---|---|---|
| Esqueleto | Impactos y vibraciones | Fuerza 1, agilidad 3 | Puede pasar por una abertura estrecha |
| Zombi | Visión borrosa y calor | Fuerza 3, agilidad 1 | Puede abrir una puerta pesada |
| Cadáver fresco | Visión, humedad y olores | Fuerza 2, agilidad 2 | Percibe pistas ambientales y puede abrir la puerta exterior atascada |

Fuerza y agilidad son rangos relativos de diseño en una escala de 1 a 3, no medidas físicas.

Las descripciones cambian según el cuerpo poseído. La meta es combinar la información y las habilidades disponibles para abrirse paso por la prisión.

## Estado actual

El proyecto tiene un prototipo jugable de escritorio con:

- Un mapa fijo de siete habitaciones conectadas.
- Movimiento cardinal, observación y selección de cadáver desde la interfaz.
- Un panel lateral de acciones, un espacio central reservado para el futuro mapa dibujado y una columna de percepción con historial desplegable.
- Percepción filtrada por los sentidos de cada cadáver.
- Barreras que comprueban fuerza o agilidad.
- Una ruta de escape y una condición de victoria.
- Guardado automático local y opción para continuar la partida.
- Opciones de tamaño de ventana, escala de texto y movimiento reducido.
- Pruebas automáticas de mecánicas, persistencia y flujos de interfaz.

Las mecánicas todavía son una base de demostración. El espacio central es un marcador de posición: dibujar y recordar el calabozo gastando energía aún no está implementado. Tampoco hay generación procedural conectada al juego, inventario, enemigos ni recursos de posesión. El generador de `pruebas.py` es determinista y produce habitaciones conectadas, pero aún no alimenta el mapa jugable.

## Cómo ejecutar

Desde la carpeta del proyecto, en Windows:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Para ejecutar las pruebas (en entornos sin pantalla, usa `QT_QPA_PLATFORM=offscreen`):

```powershell
.\.venv\Scripts\python.exe -m unittest -v
```

La interfaz requiere PySide6. Las partidas y opciones se guardan en `%LOCALAPPDATA%\NecromancerDungeon` en Windows; en otros sistemas se usa `~/.local/share/NecromancerDungeon`.

## Interfaz

| Control | Acción |
|---|---|
| Menú: **Nueva partida** | Iniciar partida y guardar el estado inicial |
| Menú: **Continuar** | Cargar el último guardado disponible |
| Juego: direcciones cardinales | Mover el cadáver activo |
| Juego: **Observar** | Consultar los sentidos del cadáver actual |
| Juego: botones de cadáver | Cambiar el cuerpo controlado |
| Juego: **Historial** | Desplegar las descripciones recibidas durante esta sesión |
| **Opciones** | Cambiar tamaño de ventana, texto y movimiento reducido |

## Estructura del proyecto

| Archivo | Responsabilidad |
|---|---|
| [main.py](./main.py) | Entrada de la aplicación de escritorio |
| [desktop_ui.py](./desktop_ui.py) | Pantallas, controles, presentación de percepciones y animación |
| [app_settings.py](./app_settings.py) | Preferencias validadas de la interfaz |
| [persistence.py](./persistence.py) | Guardado automático y almacenamiento JSON atómico |
| [corpse.py](./corpse.py) | Definición, atributos y sentidos de los cadáveres |
| [player.py](./player.py) | Cadáver actualmente controlado |
| [prision.py](./prision.py) | Habitaciones, conexiones y barreras del mapa |
| [events.py](./events.py) | Resultados estructurados y percepciones filtradas por sentidos |
| [game_state.py](./game_state.py) | Estado de partida y reglas; no imprime ni formatea mensajes |
| [test_game.py](./test_game.py) | Pruebas de las reglas del prototipo |
| [test_dungeon_generation.py](./test_dungeon_generation.py) | Determinismo y conectividad del generador en pruebas headless |
| [test_persistence.py](./test_persistence.py) | Pruebas de guardado y preferencias |
| [test_desktop_ui.py](./test_desktop_ui.py) | Pruebas automatizadas de flujos de interfaz |
| [pruebas.py](./pruebas.py) | Generador procedural determinista headless; no forma parte del mapa jugable actual |

## Skills de agentes

Las skills de diseño de sistemas, combate, gameplay programming, IA, generación procedural, TDD, depuración e interfaz están en [.github/skills/](./.github/skills/README.md). Las skills UI/TUI apoyan el trabajo de presentación; la lógica del juego debe seguir separada del dominio conforme a `core-game-systems`.

## Próximos pasos posibles

1. Hacer que las pistas sensoriales sean necesarias para resolver situaciones, no solo descripciones.
2. Dar una identidad y propósito narrativo a los cadáveres encontrados en la prisión.
3. Añadir objetos, puertas con llaves, peligros y eventos.
4. Diseñar una partida corta con progresión y decisiones.
5. Incorporar generación aleatoria solo cuando las reglas del mapa fijo estén bien probadas.
