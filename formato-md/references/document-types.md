# Tipos documentales

Estructura esperada por tipo. `scripts/mdcheck.py` valida las secciones mínimas (columna «Obligatorias»); el resto es recomendación. Un encabezado cumple una sección si contiene alguno de los sinónimos, sin distinguir acentos ni mayúsculas.

## Contenido

1. Cómo se elige el tipo
2. Tipos con secciones obligatorias
3. Tipos sin secciones obligatorias
4. Reglas comunes

## 1. Cómo se elige el tipo

1. El campo `document_type` de la solicitud, si existe.
2. El nombre del archivo de salida o de origen (`README.md`, `SKILL.md`, `progress.md`...).
3. `generic`, sin secciones obligatorias.

No uses una plantilla genérica para todos los documentos y no añadas secciones que no tengan contenido real.

## 2. Tipos con secciones obligatorias

### `readme`

- Obligatorias: Propósito o Descripción; Instalación; Uso.
- Recomendadas: Requisitos, Configuración, Estructura del proyecto, Referencias.
- Plantilla: `templates/readme.template.md`.

### `progress`

- Obligatorias: Estado actual; Trabajo realizado; Evidencias; Pendientes; Bloqueos; Próximas acciones.
- Cada elemento de «Trabajo realizado» debería apuntar a una evidencia (archivo, commit, salida de comando).
- Plantilla: `templates/progress.template.md`.

### `decisions`

- Obligatorias: Decisión; Contexto; Alternativas; Justificación; Consecuencias.
- Recomendada: Responsable, cuando se conozca.
- Plantilla: `templates/decisions.template.md`.

### `architecture`

- Obligatorias: Contexto; Componentes; Decisiones.
- Recomendadas: Flujos, Riesgos, Restricciones.
- Plantilla: `templates/architecture.template.md`.

### `requirements`

- Obligatorias: Alcance; Requisitos; Criterios de aceptación.
- Cada requisito debe poder verificarse de forma observable.

### `implementation`

- Obligatorias: Alcance; Cambios o Implementación; Pruebas o Validación.

### `testing`

- Obligatorias: Alcance; Casos o Pruebas; Resultados.
- Distingue pruebas ejecutadas de pruebas pendientes o bloqueadas.

### `audit`

- Obligatorias: Alcance; Criterios; Hallazgos; Evidencias; Riesgos; Recomendaciones; Limitaciones.
- Plantilla: `templates/audit.template.md`.

### `report`

- Obligatorias: Resumen; Hallazgos o Resultados; Conclusiones o Recomendaciones.
- Plantilla: `templates/report.template.md`.

## 3. Tipos sin secciones obligatorias

### `skill`

Se valida el front matter, no las secciones:

- `name`: minúsculas, números y guiones; máximo 64 caracteres; sin las palabras reservadas anthropic ni claude; igual al nombre de la carpeta.
- `description`: obligatoria, máximo 1024 caracteres, sin etiquetas XML y en tercera persona.
- Cuerpo de menos de 500 líneas; el detalle va en archivos de `references/` enlazados desde `SKILL.md`, a un solo nivel de profundidad.
- Metadatos propios de una plataforma van en `metadata` o en archivos auxiliares (por ejemplo `agents/openai.yaml`), no como campos nuevos de primer nivel.

### `agents` y `claude`

Archivos de instrucciones para agentes (`AGENTS.md`, `CLAUDE.md`). No hay secciones obligatorias. Recomendado: comandos de compilación y prueba, convenciones del proyecto, límites y condiciones de detención. Usa instrucciones observables y evita las ambiguas («haz lo correcto»).

### `changelog`

Debe tener al menos un encabezado de versión con formato `x.y.z` (por ejemplo `## [1.0.0] - 2026-10-10`) y agrupar los cambios en Añadido, Cambiado, Corregido o Eliminado.

### `generic`

Sin secciones obligatorias. Se aplican solo las reglas comunes.

## 4. Reglas comunes

- Un único `#` y jerarquía sin saltos.
- Sin secciones vacías ni encabezados duplicados dentro de la misma sección.
- Separa hechos, supuestos, inferencias, recomendaciones, decisiones y pendientes.
- Los valores de ejemplo se marcan como ejemplo. Los comandos ejecutados se distinguen de los ilustrativos.
- Sin marcadores `{{...}}` sin sustituir en el documento entregado.
