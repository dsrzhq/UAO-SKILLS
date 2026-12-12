# Formato MD

Skill de ingeniería documental en Markdown. Crea, convierte, mejora, audita y valida archivos `.md` a partir de texto, resultados de IA y documentos, sin sobrescribir originales.

Identificador técnico: `formato-md` · Nombre visible: Formato MD · Versión: 1.0.2 · Licencia: CC-BY-4.0

## Qué hace

| Modo | Entrada | Resultado |
| --- | --- | --- |
| ENHANCE | Un `.md` existente | Versión mejorada en un archivo nuevo |
| CREATE | Texto, instrucciones o resultados | Documento Markdown estructurado |
| CONVERT | PDF, DOCX, TXT, HTML, CSV, JSON, XML, RTF, ODT, DOC | Markdown con informe de pérdidas |
| AGENTIC | Salida Markdown de otro agente | `progress.md`, `decisions.md`, `audit.md`, `README.md`... normalizados |

Niveles: `normalize` (solo formato), `optimize` (por defecto; estructura y claridad) y `engineer` (valor operativo).

El modelo hace el trabajo semántico. Los scripts extraen, normalizan, validan, comparan con el original, escriben sin sobrescribir y devuelven un estado interpretable por máquina.

## Requisitos

- Python 3.10 o superior. El núcleo no necesita paquetes externos.
- Opcionales: `pdfplumber` o `pypdf` (PDF), `tesseract` y `pdftoppm` (OCR), `pandoc` (ODT, RTF), LibreOffice (DOC).
- `python3 scripts/optimd.py doctor` informa qué hay disponible en el equipo.

Sin Python ni ejecución de código, la skill sigue sirviendo: aplica `references/guia-markdown.md` y declara la validación como «revisado estáticamente».

## Instalación

Ver `references/platforms.md`. En Claude Code o Codex, copia la carpeta `formato-md/` a `~/.claude/skills/` o `~/.agents/skills/`. En claude.ai o ChatGPT, sube el ZIP correspondiente.

## Uso

En una plataforma con la skill instalada, pide la tarea en lenguaje natural o invoca `/formato-md` (Claude Code), `$formato-md` (Codex) o `@formato-md` (ChatGPT):

- «Usa formato-md para mejorar este README.md.»
- «Convierte este PDF en Markdown con formato-md.»
- «Genera un progress.md con formato-md a partir de este resultado.»

Desde la línea de comandos, dentro de la carpeta de la skill:

```bash
python3 scripts/optimd.py run --source-path informe.docx --level normalize --renderer gfm
python3 scripts/mdcheck.py README.md --dialect gfm --doc-type readme
python3 scripts/fidelity.py original.md mejorado.md
python3 scripts/extract.py manual.pdf --out manual.md --report manual.json
```

El contrato multiagente (solicitud, respuesta, errores) está en `references/contract.md`.

Los nombres `optimd.py`, las variables `OPTIMD_*` y la salida `<nombre>.optimd.md` se conservan del diseño original para no alterar el comportamiento validado.

## Estructura

```text
formato-md/
├── SKILL.md                  instrucciones y metadatos de la skill
├── README.md                 este archivo
├── CHANGELOG.md
├── contract.schema.json      esquema de solicitud y respuesta
├── agents/openai.yaml        metadatos de interfaz para Codex y ChatGPT
├── assets/                   íconos 48 y 512 px
├── references/               guía Markdown, tipos documentales, QA, contrato, plataformas
├── scripts/                  optimd.py, extract.py, mdcheck.py, fidelity.py, package.py
└── templates/                *.template.md
```
