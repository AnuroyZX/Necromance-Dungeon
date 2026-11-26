---
name: systematic-debugging
description: "Investiga fallos, pruebas fallidas o resultados inesperados de gameplay para hallar la causa raíz antes de modificar código."
---

# Systematic Debugging

No propongas ni apliques una corrección hasta que la evidencia identifique la causa raíz. Prioriza reproducción determinista y pruebas headless.

## Proceso

1. **Reproducir:** captura el comando, estado inicial, entradas, parámetros, semilla y resultado observado. Reduce el caso sin eliminar el fallo.
2. **Localizar:** sigue datos desde la acción hasta el estado/resultados; inspecciona límites entre dominio, generación y presentación. Compara el resultado actual con el esperado.
3. **Formar una hipótesis:** relaciona una causa concreta con la evidencia y diseña la comprobación más pequeña que pueda refutarla o confirmarla.
4. **Probar la causa:** añade o ejecuta una prueba focalizada. En generación aleatoria, fija semilla y parámetros; en secuencias, registra transiciones del estado.
5. **Corregir la fuente:** modifica el productor de la regla incorrecta, no una capa posterior que solo disimula el síntoma.
6. **Verificar:** demuestra primero que la prueba de regresión falla antes del arreglo cuando sea posible; luego ejecuta la focalizada y las pruebas relacionadas.
7. **Comunicar:** explica causa raíz, evidencia, cambio, pruebas ejecutadas y limitaciones restantes.

## Reglas

- No cambies varias variables a la vez durante el diagnóstico.
- No añadas valores por defecto silenciosos, catches amplios ni resultados de éxito falsos para ocultar el error.
- No atribuyas un fallo a azar si puede hacerse reproducible con una semilla.
- Si el fallo no se reproduce, informa qué datos faltan y no declares resuelto el problema.
- Evita el arreglo parche hasta comprender el flujo de estado y sus invariantes.

## Fuente

Adaptación de [systematic-debugging](https://github.com/obra/superpowers/tree/main/skills/systematic-debugging), enfocada en depuración de lógica y simulaciones headless.
