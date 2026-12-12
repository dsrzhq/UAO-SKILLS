## 1.0.2

- Renombrado a formato-md (antes dsrz-optimd 1.0.1). Sin cambios de comportamiento en los scripts.
- Eliminado install.sh (crea enlaces simbólicos a Drive; obsoleto).
- Guía Markdown renombrada a references/guia-markdown.md.
- Dependencia de otras skills eliminada: funciona sola.
- Licencia CC-BY-4.0.

# Changelog

Formato basado en Keep a Changelog. Versionado semántico.

## [1.0.1] - 2026-10-29

### Cambiado

- Versión 1.0.1 en `SKILL.md` y `scripts/_common.py`. El ZIP 1.0.0 ya no coincidía con la fuente maestra.
- Documentación en `README.md` y `references/platforms.md` respecto al ZIP 1.0.0. Sin cambios de comportamiento en los scripts.

## [1.0.0] - 2026-10-10

### Añadido

- Skill `optimd` con cuatro modos (ENHANCE, CREATE, CONVERT, AGENTIC) y tres niveles (normalize, optimize, engineer).
- `scripts/extract.py`: conversión a Markdown de md, txt, html, csv, json, xml, docx (biblioteca estándar), pdf (pdfplumber o pypdf, OCR con tesseract y pdftoppm), odt y rtf (pandoc; si este no tiene lector, LibreOffice) y doc (LibreOffice). Reporte de pérdidas.
- `scripts/mdcheck.py`: validación de sintaxis, jerarquía, cercas, enlaces, extensiones, secretos, patrones de inyección, secciones por tipo documental y front matter de SKILL.md. Normalización mecánica con `--fix`.
- `scripts/fidelity.py`: comparación original y resultado (URLs, rutas, cifras, código, vocabulario).
- `scripts/optimd.py`: CLI del contrato multiagente con esquema JSON (`contract.schema.json`), estados y acciones siguientes interpretables por máquina.
- `scripts/package.py` y `scripts/install.sh`: empaquetado reproducible e instalación por enlace simbólico sin sobrescribir.
- Referencias: guía DSRZ de Markdown revisada, tipos documentales, controles QA, contrato y compatibilidad por plataforma.
- Plantillas: readme, progress, decisions, architecture, audit y report.

### Compatibilidad

- Python 3.10 o superior. Núcleo sin dependencias externas.
- Estado por plataforma en `references/platforms.md`.

### Limitaciones conocidas

- PDF con columnas múltiples puede mezclar el orden de lectura.
- La estructura inferida de TXT y PDF es heurística y se marca para revisión.
- OCR requiere `tesseract` y `pdftoppm`; sin ellos, un PDF escaneado devuelve un error controlado.
- Las imágenes, notas al pie, cuadros de texto y celdas combinadas de DOCX no se convierten; se registran como pérdidas.
