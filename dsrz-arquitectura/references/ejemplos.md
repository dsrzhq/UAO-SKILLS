# Ejemplos de uso

Tres casos para ver cómo cambia la arquitectura con la complejidad. Son ilustrativos, no datos de un proyecto real.

## Contenido

1. Sencillo: presentación
2. Intermedio: curso
3. Complejo: aplicación SaaS

## 1. Sencillo: presentación

Entrada: «Necesito una presentación de 15 diapositivas sobre el cierre trimestral para el jueves».

Preguntas (solo lo que cambia): ¿quién presenta y con qué herramienta de IA trabajas? ¿Tienes el material de origen o hay que investigarlo?

Clasificación: sencillo. Una persona, días, un entregable, sin código ni datos sensibles.

```text
cierre-trimestral/
├── README.md
├── fuentes/
├── trabajo/
└── entregable/
```

Sin archivo de instrucciones: las reglas caben en el README. `entregable/` se crea cuando exista la versión final. No hay `requirements.md` ni `decisions.md`: no aportan en un trabajo de días.

## 2. Intermedio: curso

Entrada: «Quiero crear un curso de Microsoft 365 Copilot para mandos medios, en cuatro módulos, con apoyo de Claude».

Preguntas: ¿herramienta de IA principal y dónde se guarda el proyecto? ¿Quién valida el contenido antes de usarlo? ¿Hay material existente?

Clasificación: intermedio. Semanas, varios entregables por módulo, validación por una lista de verificación.

```text
curso-copilot/
├── README.md
├── CLAUDE.md
├── requirements.md
├── decisions.md
├── progress.md
├── fuentes/
├── entregables/
│   ├── modulo-1/
│   └── ...
└── tests/
```

`requirements.md` registra objetivos de aprendizaje con criterios de aceptación; `tests/` guarda la lista de verificación de cada módulo. `architecture.md` no se crea: no hay componentes técnicos. `handoff.md` se añade en la primera pausa larga.

## 3. Complejo: aplicación SaaS

Entrada: «Una aplicación de gestión para administradores de condominios, con cuentas de usuarios, cobros y varios agentes de IA que ayudan a redactar comunicados».

Preguntas: ¿hay repositorio o código existente? ¿Qué datos personales o financieros maneja? ¿Qué puede hacer cada agente sin aprobación? ¿Quién aprueba cambios?

Clasificación: complejo. Meses, código, datos sensibles, varios agentes con permisos.

```text
condominios-app/
├── README.md
├── AGENTS.md
├── CLAUDE.md          (importa AGENTS.md)
├── requirements.md
├── architecture.md
├── decisions.md
├── progress.md
├── handoff.md
├── docs/
│   ├── seguridad.md
│   └── operacion.md
├── agentes/
│   └── redactor-comunicados.md
├── src/
├── tests/
├── evals/
├── .env.example
└── .gitignore
```

`docs/seguridad.md` define qué datos nunca ve la IA; `agentes/redactor-comunicados.md` fija sus herramientas y que no envía sin aprobación; `evals/` mide la calidad de los comunicados al cambiar el modelo. La skill recomienda Git pero no ejecuta `git init` sin petición expresa.
