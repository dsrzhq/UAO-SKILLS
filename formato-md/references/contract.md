# Contrato multiagente

Interfaz para que otro agente invoque optimd y reciba un estado que pueda interpretar sin leer prosa. Está implementada como línea de comandos (`scripts/optimd.py run`). No existe un servicio HTTP ni una API en red. El esquema JSON exacto está en `contract.schema.json`, y el propio script lo usa para validar solicitud y respuesta.

## Contenido

1. Cómo invocarlo
2. Solicitud
3. Respuesta
4. Códigos de error
5. Cómo decide el agente invocador
6. Ejemplos
7. Garantías y límites

## 1. Cómo invocarlo

```bash
python3 scripts/optimd.py run --request solicitud.json [--response respuesta.json]
python3 scripts/optimd.py run --request - < solicitud.json
python3 scripts/optimd.py run --source-path ORIGEN --level normalize
```

La respuesta JSON siempre se imprime en la salida estándar. Con `--response` se guarda además en un archivo (no se sobrescribe uno existente).

| Código de salida | Significado |
| --- | --- |
| 0 | `ok` u `ok_with_warnings` |
| 1 | `failed` |
| 2 | `needs_input` |
| 64 | Uso incorrecto de la línea de comandos |

## 2. Solicitud

Ningún campo es obligatorio por sí solo, pero se exige exactamente uno de `source_path` o `source_content`. Los campos desconocidos se rechazan.

| Campo | Tipo | Valores / valor por defecto | Descripción |
| --- | --- | --- | --- |
| `source_path` | texto | | Archivo de origen (cualquier formato soportado) |
| `source_content` | texto | | Contenido en línea; no puede estar vacío |
| `source_type` | texto | `file`, `text`, `markdown`, `agent_output`; se infiere | Naturaleza del origen. `file` exige `source_path` |
| `draft_path` / `draft_content` | texto | ninguno; solo uno de los dos | Resultado ya redactado por el agente. Se normaliza, valida y compara con el origen |
| `document_type` | texto | `generic`; se infiere del nombre | `readme`, `skill`, `agents`, `claude`, `progress`, `decisions`, `architecture`, `requirements`, `implementation`, `testing`, `changelog`, `audit`, `report`, `generic` |
| `improvement_level` | texto | `optimize` | `normalize`, `optimize`, `engineer` |
| `mode` | texto | se infiere | `enhance`, `create`, `convert`, `agentic` |
| `target_renderer` | texto | `portable` | `portable`, `commonmark`, `gfm` |
| `output_path` | texto | `<origen>.optimd.md`, o `./optimd-output/<tipo>.md` sin archivo de origen | Debe terminar en `.md` |
| `preservation_policy` | texto | `keep_original` | `overwrite_authorized` solo si el usuario autorizó reemplazar |
| `validation_required` | booleano | `true` | Con `false` no se ejecutan controles |
| `ocr_policy` | texto | `auto` | `off` desactiva el OCR |
| `contract_version` | texto | | Informativo |

Reglas:

- Con nivel `optimize` o `engineer` y sin borrador, el resultado es la línea base mecánica y se avisa con `W_BASELINE_ONLY`.
- El borrador pasa siempre por la normalización mecánica de nivel 1.
- Si `output_path` existe y la política es `keep_original`, se escribe un hermano `.optimd`, `.optimd-2`... y se avisa.

## 3. Respuesta

| Campo | Tipo | Descripción |
| --- | --- | --- |
| `contract_version` | texto | Versión del contrato |
| `status` | texto | `ok`, `ok_with_warnings`, `needs_input`, `failed` |
| `next_action` | texto | `accept`, `fix`, `retry`, `escalate`, `stop` |
| `mode`, `improvement_level` | texto o nulo | Valores efectivos |
| `output_path`, `output_filename` | texto o nulo | Archivo realmente escrito; nulo si falló |
| `document_type` | texto o nulo | Tipo efectivo |
| `validation_status` | texto | `passed`, `passed_with_warnings`, `failed`, `not_run` |
| `warnings` | lista | `{code, message, severity, line?, count?}`; `severity` es `warning` o `info` |
| `errors` | lista | `{code, message, recoverable, hint?, line?}` |
| `questions` | lista de texto | Preguntas para el usuario cuando `status` es `needs_input` |
| `source_traceability` | objeto | Procedencia: ver abajo |
| `checks` | objeto | Resultados de mdcheck, fidelity, extracción y entrega |

`source_traceability` incluye `source_type`, `source_path`, `source_sha256`, `source_bytes`, `source_sha256_after`, `original_unchanged`, `extractor`, `encoding`, `pages`, `draft_provided`, `output_sha256`, `extraction_losses`, `generated_at` y `optimd_version`.

`status` es `ok_with_warnings` solo si hay advertencias con `severity: warning`; las de `info` no lo provocan.

## 4. Códigos de error

| Código | `next_action` | Recuperable | Causa |
| --- | --- | --- | --- |
| `E_INVALID_REQUEST` | `fix` | sí | Solicitud fuera del esquema, o ambos/ninguno de los orígenes |
| `E_EMPTY_INPUT` | `fix` | sí | Texto o archivo vacío |
| `E_SOURCE_NOT_FOUND` | `fix` | sí | El archivo no existe o no es un archivo |
| `E_UNSUPPORTED_FORMAT` | `stop` | no | Extensión sin extractor |
| `E_DEPENDENCY_MISSING` | `escalate` | sí | Falta una biblioteca o herramienta; el `hint` dice cuál instalar |
| `E_OCR_UNAVAILABLE` | `escalate` | sí | PDF sin texto y OCR no disponible o sin resultado; `status` es `needs_input` |
| `E_PARSE_FAILED` | `stop` | no | Archivo corrupto, cifrado o malformado |
| `E_TOO_LARGE` | `stop` | no | Supera el límite (50 MB por defecto, `OPTIMD_MAX_BYTES`) |
| `E_IO` | `retry` | sí | Fallo al leer o escribir |
| `E_SOURCE_MODIFIED` | `stop` | no | El origen cambió durante la ejecución |
| `E_INTERNAL` | `escalate` | no | Defecto de optimd; incluir la respuesta al reportarlo |

Los errores de validación de Markdown (por ejemplo `E_FENCE_UNCLOSED`) devuelven `status: failed` con el archivo escrito para inspección y `next_action: fix`.

## 5. Cómo decide el agente invocador

1. `accept`: usar `output_path`.
2. `fix`: leer `warnings` y `errors`, corregir el borrador y repetir la llamada. Si tras dos intentos persiste, escalar.
3. `retry`: repetir la misma solicitud una vez.
4. `escalate`: detenerse y trasladar `questions`, `errors[].hint` o las advertencias de credenciales a una persona.
5. `stop`: no reintentar; informar el motivo.

## 6. Ejemplos

Solicitud (resultado de un agente convertido en `progress.md`):

```json
{
  "source_type": "agent_output",
  "source_content": "Hice 3 cambios. Pendiente: revisar pruebas.",
  "draft_path": "/tmp/borrador-progress.md",
  "document_type": "progress",
  "improvement_level": "engineer",
  "output_path": "/proyecto/progress.md"
}
```

Respuesta resumida (valores de ejemplo):

```json
{
  "contract_version": "1.0.0",
  "status": "ok",
  "next_action": "accept",
  "mode": "agentic",
  "improvement_level": "engineer",
  "output_path": "/proyecto/progress.md",
  "output_filename": "progress.md",
  "document_type": "progress",
  "validation_status": "passed",
  "warnings": [],
  "errors": [],
  "source_traceability": {
    "source_type": "agent_output",
    "source_path": null,
    "source_sha256": "EJEMPLO",
    "original_unchanged": true,
    "draft_provided": true
  }
}
```

Respuesta de error (PDF escaneado sin OCR):

```json
{
  "status": "needs_input",
  "next_action": "escalate",
  "output_path": null,
  "errors": [{"code": "E_OCR_UNAVAILABLE", "recoverable": true,
              "message": "El PDF no tiene texto seleccionable...",
              "hint": "Instalar tesseract y poppler (pdftoppm) y reintentar..."}],
  "questions": ["Instalar tesseract y poppler (pdftoppm) y reintentar..."]
}
```

## 7. Garantías y límites

- Garantizado por el código: la respuesta cumple el esquema, el origen no se modifica, no se sobrescribe sin autorización, y el archivo escrito existe y es UTF-8.
- No garantizado: que el contenido semántico del borrador sea correcto. El script compara datos objetivos con el origen y no juzga el significado.
- El contrato no incluye autenticación ni acceso remoto. Quien lo invoque debe tener permisos sobre las rutas que indique.
