# Blueprint de la app

Estructura del blueprint que entrega la skill (alcance A). Deriva de la plantilla de `the-architect` 2.5.0 (MIT; aviso en `LICENSE-THIRD-PARTY.md`), adaptada a texto: no hay carpetas, paquetes ni comandos de shell.

## Disparador

Escala de `dsrz-arquitectura` 0.1.1 (filas de mayor peso):

| Fila | Sencillo | Intermedio | Complejo |
|---|---|---|---|
| Código o automatización | No | Ligero o un flujo | Producción, integraciones, SaaS |
| Datos sensibles o permisos | No | Puntuales | Sí, con control de acceso |
| Participantes | 1 persona | 1 a 3 | Equipo o varios agentes |

Se entrega el blueprint si el usuario lo pide ("blueprint", "plano", "arquitectura completa") o si al menos dos de esas tres filas caen en Complejo. Si no, va la oferta de una línea.

## Reglas

1. **Ningún marcador sobrevive.** Si una sección no aplica, escribe "No aplica: <motivo de una línea>". Ninguna otra sección puede depender de una que no aplica.
2. **Opinión con motivo.** Cada elección lleva su porqué real, no una repetición del nombre.
3. **Sin versiones ni nombres de modelo.** Herramientas por tipo y propósito; modelos solo como tipo.
4. **Numeración fija.** Usa los números de la tabla para que el conteo sea verificable.

## Los 20 elementos

| # | Elemento | Qué contiene | Adaptación |
|---|---|---|---|
| §1 | Visión y no-objetivos | Problema, usuarios, resultado esperado y lo que la app no hará | — |
| §2 | Herramientas | Tipo de herramienta por capa (interfaz, datos, integraciones) y por qué | Sin versiones |
| §3 | Estructura de carpetas | Árbol del proyecto | Ver "Fuente del árbol" |
| §4 | Modelo de datos | Entidades, campos clave y relaciones | — |
| §5 | Interfaces y API | Operaciones principales, entradas y salidas | Texto, sin código |
| §6 | Arquitectura de la interfaz | Pantallas, navegación y estados | — |
| §7 | Sistema de diseño | Tono visual, componentes y reglas de accesibilidad visual | — |
| §8 | Autenticación y autorización | Quién entra, cómo y qué puede hacer cada rol | — |
| §9 | Orden de construcción | Fases con `Do` y `Done when` en texto, y la subsección "Tareas" (lista numerada) | Sin `Verify` de shell ni tags de git; sin §9.1 |
| §10 | Entorno | Dónde se trabaja: nube, computadora, repositorios | Texto; `[RUTA]` permitida aquí |
| §11 | Dependencias | Servicios externos y por qué; riesgos de cada uno | Sin versiones |
| §12 | Despliegue | Dónde y cómo se publica, y cómo se revierte | Texto |
| §13 | Pruebas | Criterios binarios y cómo se comprueba cada uno | — |
| §14 | Seguridad y secretos | Datos sensibles, manejo de secretos y permisos mínimos | — |
| §15 | Accesibilidad | Criterios mínimos para personas con discapacidad | — |
| §16 | Observabilidad y costo | Qué se registra, alertas y fuentes de costo | — |
| §17 | Rutas de modelo | Qué tipo de modelo hace qué tarea y por qué | Solo tipo de modelo |
| §19 | Espacio del agente | Contenido de las instrucciones del agente, que alimenta Instrucciones del proyecto | Solo ese contenido; no se crean archivos |
| §20.2 | Riesgos | Tres riesgos con probabilidad, impacto y mitigación | Revisión interna, sin pre-mortem de 8 ángulos |
| §20.3 | Decisiones | Decisiones tomadas, alternativa descartada y motivo | — |

**Excluidas:** §9.1 (paridad y corte de migraciones: solo migraciones); §18 (skills recomendadas: no hay instalación en Proyectos); §20.1 y §20.4 (compuerta de comandos y siguiente paso del plugin).

## Fuente del árbol (§3)

- Con carpeta local o repositorio dado: el árbol de `dsrz-arquitectura`, si está disponible, marcado "propuesta"; sin ella, árbol propio con el aviso de fallback.
- Sin carpeta ni repositorio: árbol genérico marcado "Propuesta genérica, no basada en tu carpeta", con el aviso "No hay carpeta ni repositorio: revisa el árbol antes de crear carpetas."

## Cierre del blueprint

La última línea del blueprint es:

```text
Elementos incluidos: N de 20; marcadores abiertos: 0
```

N cuenta los elementos de la tabla presentes con contenido o con "No aplica" y su motivo.

## Tope de longitud

- Primer mensaje con blueprint: 32,000 caracteres como máximo, medido con `scripts/contar.py`.
- Si no cabe: campos y Avisos primero, con la línea "El blueprint no cabe en este mensaje. Escribe blueprint y te lo entrego."; el blueprint, en el turno siguiente.
- El blueprint no cuenta en los límites de Instrucciones del proyecto ni de Objetivo inicial.
