# Campos del Proyecto de Claude

Mapa de los dieciséis campos que configura la skill. Las etiquetas son literales de la interfaz.

## Fuente

- **Fecha de captura:** 2026-12-10, capturas 1 a 7.
- **Ruta permanente de las capturas:** `Mi unidad/_gestion/capturas/dsrz-claude-projects/2026-12-10/` (`1.png` a `7.png`).
- **Pantallas:** 1 Nuevo proyecto; 2 General; 3 Notificaciones; 4 Entorno; 5 Uso; 6 Avanzada; 7 Memoria.

Si la interfaz cambia, actualiza este archivo con capturas nuevas y su fecha.

## Mapa de campos

| # | Campo (etiqueta literal) | Captura | Tipo | Límite o valores | Valor por defecto | Lo que entrega la skill |
|---|---|---|---|---|---|---|
| 1 | Nombre | 1 | texto | — | — | Nombre propuesto |
| 2 | ¿En qué quieres trabajar? | 1 | texto opcional | — | — | Meta: objetivo y criterio de éxito |
| 3 | Contexto | 1 | archivos o carpetas | — | Sin archivos | Archivos propuestos, marcados "por crear" o "existente" |
| 4 | Nombre e icono | 2 | texto + icono | — | Icono: a verificar | Nombre; icono propuesto, marcado "a verificar" |
| 5 | Instrucciones del proyecto | 2 | texto | Máx. 16,000 ("0 / 16,000") | — | Bloque copiable con conteo |
| 6 | Coordinador | 2 | desplegable | Nombre exacto de la lista | Tipo: el modelo más capaz | Tipo recomendado y aviso de verificar el desplegable |
| 7 | Hilos | 2 | desplegable | Nombre exacto de la lista | Tipo: el equilibrado entre velocidad y costo | Tipo recomendado y aviso |
| 8 | Esfuerzo (en Hilos) | 2 | desplegable | Sin captura de sus valores | a verificar | "a verificar" con aviso |
| 9 | Continuar hilos automáticamente | 2 | interruptor | on/off | on | on, con motivo de una línea |
| 10 | Notificarme sobre este proyecto | 3 | interruptor | on/off | on | on |
| 11 | Necesita tu intervención | 3 | casilla | on/off | on | on |
| 12 | Claude en el chat principal | 3 | casilla | on/off | on | on |
| 13 | Respuestas de Claude en hilos | 3 | casilla | on/off | off | off |
| 14 | Entorno de nube (Repositorios en cada hilo) | 4 | Default + lista de repositorios | Repositorios confirmados | Sin repositorios | Repositorios confirmados, o ninguno |
| 15 | Tu computadora (carpetas sin preguntar) | 4 | Activado/Desactivado + carpetas | Ruta dada por el usuario | Desactivado | Carpeta dada; `[RUTA]` si se activa sin carpeta |
| 16 | Objetivo inicial | 7 | texto | Máx. 8,000 ("6 / 8,000") | — | Texto redactado con conteo |

Los valores por defecto son una propuesta: el usuario decide. Cada interruptor y casilla lleva un motivo de una línea.

## Lo que no se configura

- **Uso** (captura 5): solo lectura.
- **Avanzada** (captura 6): Pausar, Reiniciar y acceso de depuración a otro proyecto. Recomendación: no conceder acceso a otro proyecto.
- **Memoria automática** (`MEMORY.md`): la genera Claude.
- **Archivos de memoria** (captura 7).

## Cobertura

Un campo "a verificar" cuenta como cubierto solo si aparece en la tabla de campos con su aviso en Avisos.

## Límites y conteo

| Campo | Límite de la interfaz | Límite efectivo (−2 %) |
|---|---|---|
| Instrucciones del proyecto | 16,000 | 15,680 |
| Objetivo inicial | 8,000 | 7,840 |
| Primer mensaje de la skill | — | 32,000 |

- **Modo de conteo:** codepoints (modo por defecto de `scripts/contar.py`). Los modos `--utf16` y `--bytes` sirven para comparar con la interfaz.
- **Modo que usa la interfaz:** sin comparar. Cuando Diego pegue un texto de prueba y anote el contador, se registra aquí el modo que coincide. Hasta entonces rige el margen del 2 %.

## Recorte

1. Ejemplos.
2. Reglas de formato repetidas.
3. Contexto redundante.

Nunca se recortan: la meta, los criterios de éxito, las reglas de entorno y seguridad ni la lista de lo que el proyecto no hace.
