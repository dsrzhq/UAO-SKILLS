# Niveles y estructuras

Estructura base de cada nivel. Son puntos de partida: quita lo que no aplique y añade solo con justificación.

## Contenido

1. Cómo leer las tablas
2. Nivel sencillo
3. Nivel intermedio
4. Nivel complejo
5. Elementos condicionales
6. Ruta de crecimiento

## 1. Cómo leer las tablas

Columna «Tipo»: `H` = ubicación o archivo que reconoce una herramienta concreta (hay que verificarlo en su documentación), `C` = convención propuesta para el proyecto, `K` = condicional (se crea solo si se cumple la condición). Columna «Alta»: `Inicio` o la condición.

El archivo de instrucciones del agente depende de la herramienta: `CLAUDE.md` para Claude Code, `AGENTS.md` para Codex y otras herramientas que lo lean; confirma el estado en `plataformas.md`. Con varias herramientas, deja un solo archivo con las reglas y haz que el otro lo importe o lo señale, para no mantener dos copias.

## 2. Nivel sencillo

Presentación, investigación breve, documento único. Una persona, pocos días.

```text
<proyecto>/
├── README.md
├── fuentes/
├── trabajo/
└── entregable/
```

| Elemento | Tipo | Propósito y contenido | Uso | Alta |
| --- | --- | --- | --- | --- |
| `<proyecto>/` | C | Contenedor único; nombre corto sin espacios | Todo el trabajo vive aquí | Inicio |
| `README.md` | C | Propósito, alcance, entregable, estado en una línea y siguiente paso | Se lee al empezar y se actualiza al cerrar sesión | Inicio |
| `fuentes/` | C | Material de entrada sin modificar | Solo se añade; los originales no se editan | Inicio |
| `trabajo/` | C | Borradores y notas | Se limpia al terminar | Inicio |
| `entregable/` | C | Versión final | Una sola versión vigente | Cuando exista el primer borrador final |

Sin archivo de instrucciones del agente: las reglas caben en el README. Si Diego repite las mismas indicaciones a la IA en varias sesiones, añade `AGENTS.md` o `CLAUDE.md` breve.

## 3. Nivel intermedio

Curso, automatización de un flujo, investigación con varias etapas. Semanas, 1 a 3 participantes.

```text
<proyecto>/
├── README.md
├── AGENTS.md              (o CLAUDE.md según la herramienta)
├── requirements.md
├── decisions.md
├── progress.md
├── fuentes/
├── docs/
├── entregables/
└── tests/                 (si hay automatización o criterios verificables)
```

| Elemento | Tipo | Propósito y contenido | Uso | Alta |
| --- | --- | --- | --- | --- |
| `README.md` | C | Propósito, alcance, mapa del proyecto, cómo empezar | Puerta de entrada de personas y agentes | Inicio |
| `AGENTS.md` / `CLAUDE.md` | H | Reglas de trabajo, fuentes a consultar, límites, validación | La herramienta lo carga según su documentación; confirma el comportamiento | Inicio |
| `requirements.md` | C | Requisitos con ID y criterios de aceptación | Se amplía al definir; se cita desde entregables | Inicio |
| `decisions.md` | C | Decisiones confirmadas y propuestas sin aprobar, separadas | Una entrada por decisión con fecha y motivo | Inicio |
| `progress.md` | C | Estado real, pendientes, siguiente acción | Se actualiza al cierre de cada sesión | Inicio |
| `fuentes/` | C | Material de referencia, sin modificar | Solo se añade | Inicio |
| `docs/` | C | Documentación de apoyo que no cabe en los archivos raíz | Se crea al aparecer el primer documento | Condicional |
| `entregables/` | C | Productos por etapa | Una subcarpeta por entregable cuando haya más de uno | Inicio |
| `tests/` | C | Pruebas o listas de verificación | Se ejecutan antes de cerrar una etapa | Hay automatización o criterio medible |
| `architecture.md` | C | Componentes y su relación | Solo si hay más de un componente | Condicional |
| `handoff.md` | C | Punto de continuidad | Se escribe al pausar o transferir | Primera pausa |

## 4. Nivel complejo

Aplicación SaaS, agente de IA, sistema multiagente. Meses, varios participantes o agentes, datos sensibles o producción.

```text
<proyecto>/
├── README.md
├── AGENTS.md              (y CLAUDE.md que lo importa, si se usa Claude Code)
├── requirements.md
├── architecture.md
├── decisions.md
├── progress.md
├── handoff.md
├── docs/
│   ├── seguridad.md
│   └── operacion.md
├── agentes/               (si hay varios agentes)
│   └── <rol>.md
├── src/                   (o la estructura del lenguaje elegido)
├── tests/
├── evals/                 (si hay comportamiento de IA que medir)
├── .env.example
└── .gitignore
```

| Elemento | Tipo | Propósito y contenido | Uso | Alta |
| --- | --- | --- | --- | --- |
| `README.md`, `AGENTS.md`, `requirements.md`, `decisions.md`, `progress.md` | C / H | Igual que en intermedio, con más rigor: requisitos con ID y prioridad, decisiones con alternativas descartadas | Igual que en intermedio | Inicio |
| `architecture.md` | C | Componentes, flujos de datos, fronteras de confianza, dependencias | Se actualiza cuando cambia un componente, con su decisión enlazada | Inicio |
| `handoff.md` | C | Estado exacto y prompt de reanudación | Se reescribe en cada pausa | Inicio |
| `docs/seguridad.md` | C | Datos sensibles, permisos, manejo de secretos, riesgos | Se revisa antes de cada despliegue | Hay datos sensibles o permisos de escritura |
| `docs/operacion.md` | C | Cómo se ejecuta, despliega y revierte | Lo consulta quien opera | Hay despliegue |
| `agentes/<rol>.md` | C | Un archivo por rol: objetivo, herramientas, límites, aprobación | Cada agente carga solo el suyo | Hay varios agentes |
| `src/` | C | Código | Estructura del lenguaje | Hay código |
| `tests/` | C | Pruebas automáticas | Se ejecutan antes de integrar | Hay código |
| `evals/` | C | Casos para medir el comportamiento de IA | Se ejecutan al cambiar prompts o modelos | Hay comportamiento de IA |
| `.env.example` | C | Nombres de variables sin valores | Se copia a `.env` local, que nunca se versiona | Hay credenciales |
| `.gitignore` | H (Git) | Excluye `.env`, datos locales, salidas | Se crea con el repositorio | Hay Git |

Control de versiones: recomienda Git, ramas por cambio y revisión antes de integrar, pero no ejecutes `git init` sin que Diego lo pida. Control de acceso: la IA no recibe credenciales de producción; permisos de escritura por agente, mínimos y documentados en `agentes/<rol>.md`. Aprobación: indica quién aprueba qué en `decisions.md`; la IA propone, no aprueba.

## 5. Elementos condicionales

| Elemento | Condición |
| --- | --- |
| Archivo de instrucciones del agente | Se repiten indicaciones a la IA entre sesiones, o hay más de un participante |
| `architecture.md` | Más de un componente |
| `handoff.md` | Hay pausas largas o transferencia entre personas o agentes |
| `tests/` | Hay automatización o criterios verificables |
| `evals/` | Hay comportamiento de IA que medir |
| `docs/seguridad.md` | Datos sensibles o permisos de escritura |
| `.env.example`, `.gitignore` | Credenciales o repositorio |
| Plugin o skill propia del proyecto | Se repite un procedimiento en varios proyectos |

## 6. Ruta de crecimiento

1. Sencillo pasa a intermedio cuando aparecen varias etapas, una segunda persona o una automatización: añade `requirements.md`, `decisions.md`, `progress.md` y el archivo de instrucciones.
2. Intermedio pasa a complejo cuando hay código en producción, datos sensibles o varios agentes: añade `architecture.md`, `handoff.md`, `docs/seguridad.md` y `agentes/`.
3. Al crecer, migra sin renombrar lo existente: añade archivos y enlaza; no reorganices sin permiso.
