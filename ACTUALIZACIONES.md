# Tablero de actualizaciones

Registro de los cambios implementados en el prototipo. Las ideas futuras se mantienen separadas del historial para distinguir lo construido de lo pendiente.

## Interfaz de escritorio PySide6

### Añadido

- Ventana principal con opciones para iniciar partida, continuar, abrir opciones o salir.
- Pantalla de juego con acciones a la izquierda, espacio reservado para el futuro mapa dibujado en el centro y percepción con historial desplegable a la derecha.
- Guardado automático al iniciar partida, moverse o cambiar de cadáver; el menú permite continuar desde el último estado.
- Preferencias persistentes para tamaño de ventana, escala de texto y movimiento reducido.
- Trazado de contornos de paneles con entrada escalonada, cancelación segura y una duración total inferior a 400 ms.
- La percepción inicial aparece al entrar en la partida y el texto de ayuda del panel central se adapta a la escala sin quedar recortado.

### Validación

- Pruebas de interfaz en modo Qt sin pantalla, además de pruebas de persistencia y mecánicas.
- La escala de texto actualiza también las pantallas ya abiertas y los títulos con tamaños tipográficos propios.

### Pendiente

- El panel central todavía es un marcador: el dibujo del calabozo y el gasto de energía no están implementados.
- El historial pertenece a la sesión activa y no forma parte del guardado de partida.

## 25 de noviembre de 2026 — Revisión de arquitectura y lógica

### Corregido

- La partida pasa a estado terminal explícito (`ESCAPED`); mover o poseer cadáveres después de escapar ya no cambia el dominio.
- El parser de comandos y las reglas usan la misma normalización de direcciones, evitando mantener listas duplicadas.
- Las direcciones inválidas se distinguen de los choques contra paredes.
- Los requisitos de barreras limitan sus atributos a fuerza o agilidad, y la selección se resuelve explícitamente.
- Los atributos relativos de cadáveres y los requisitos de barreras usan una escala nombrada y validan sus límites.
- El generador experimental usa RNG local con semilla, no imprime y produce habitaciones conectadas; valida dimensiones, cantidad de salas y posición inicial.
- El dominio devuelve resultados estructurados y datos de percepción; la interfaz traduce los resultados a mensajes.

### Validación

- Se añadieron pruebas para terminalidad, ruta que requiere cambiar de cadáver, direcciones inválidas y consistencia de conexiones.
- El generador se valida con un barrido determinista de 100 semillas.

## 25 de noviembre de 2026 — Base jugable

### Añadido

- Interfaz de terminal con comandos para moverse, observar, poseer cadáveres, pedir ayuda y salir.
- Tres perfiles de cadáver:
  - **Esqueleto:** percibe impactos y vibraciones; es ágil y débil.
  - **Zombi:** percibe visión borrosa y calor; es fuerte y torpe.
  - **Cadáver fresco:** percibe visión, humedad y olores; tiene atributos intermedios.
- Descripciones de habitaciones filtradas según los sentidos del cadáver controlado.
- Mapa fijo de siete habitaciones con conexiones, obstáculos y salida.
- Barreras que requieren fuerza o agilidad para avanzar.
- Normalización de acentos y espacios al buscar cadáveres; por ejemplo, se acepta «cadáver fresco» y «cadaver fresco».
- Seis pruebas automáticas para comprobar percepción, movimiento, barreras y escape.

### Comprobación

Las seis pruebas de `unittest` pasaron al implementar esta base.

## 25 de noviembre de 2026 — Skills de arquitectura y sistemas

### Añadido

- Entorno de Agent Skills para VS Code Copilot en `.github/skills/`.
- Reglas base del proyecto para separar dominio y presentación, parametrizar fórmulas y validar mecánicas sin interfaz.
- Skills de diseño de sistemas, combate, gameplay programming, IA y generación procedural.
- Skills de TDD y debugging sistemático, adaptadas a simulación headless.
- Índice y atribución de fuentes externas; el contenido local es resumen adaptado, no copia literal.

## 25 de noviembre de 2026 — Skills de interfaz

### Añadido

- Skills `frontend-design`, `animate`, `review-animations`, `ui-animation`, `ui-craft` y `tui-design` instaladas con `npx skills` para GitHub Copilot.
- Se conservaron los recursos auxiliares y el `LICENSE.txt` de `frontend-design`.
- El índice y el registro de fuentes ahora incluyen las skills de UI/TUI y sus licencias.

### Límites conocidos

- Todos los cadáveres están disponibles desde el comienzo y se puede cambiar de cuerpo en cualquier momento.
- El mapa es fijo; el generador de [pruebas.py](./pruebas.py) es un experimento separado.
- Las pistas de calor, humedad y olores se muestran como texto, pero todavía no activan mecánicas propias.
- No existen inventario, guardado de partida, enemigos, combate ni recursos de posesión.

## Pendiente — Ideas para próximas versiones

- Convertir algunas pistas sensoriales en requisitos para descubrir rutas, objetos o peligros.
- Añadir cadáveres encontrados durante la exploración, en vez de ofrecer todos desde el inicio.
- Añadir objetos y acciones de interacción.
- Incorporar progresión, recursos y guardado.
- Evaluar la generación procedural una vez que el diseño de habitaciones y rutas esté definido.
