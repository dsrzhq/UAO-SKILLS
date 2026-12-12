# Compatibilidad por plataforma

Estado de instalación de formato-md. Documentar que algo debería funcionar no equivale a haberlo ejecutado: cada fila indica la evidencia. Datos de menús y planes contrastados con la documentación oficial el 2026-11-30; pueden cambiar.

## 1. Estados permitidos

- PROBADO: reconocida y ejecutada en esa plataforma.
- DOCUMENTADO: los pasos figuran en la documentación oficial, sin prueba propia.
- NO VERIFICADO: sin evidencia.

## 2. Matriz

| Plataforma | Archivo | Quién puede | Activación | Estado |
| --- | --- | --- | --- | --- |
| Claude Code, carga con `--plugin-dir` | Carpeta del ZIP de plugin | Quien tenga Claude Code | `/formato-md:formato-md` | PROBADO en 2.1.328, macOS |
| Claude Code, carpeta personal | ZIP de skill | Quien tenga Claude Code | `/formato-md` o por descripción | DOCUMENTADO |
| Codex | ZIP de skill | Quien tenga Codex | `$formato-md` o `/skills` | DOCUMENTADO |
| claude.ai, skill | ZIP de skill | Free, Pro, Max, Ultra, Team y Enterprise | Por nombre o descripción | DOCUMENTADO |
| claude.ai, plugin | ZIP de plugin | Pro, Max, Ultra, Team y Enterprise | Por nombre o descripción | DOCUMENTADO |
| ChatGPT, skill | ZIP de skill (formato aceptado no indicado) | Business, Enterprise, Healthcare y Edu | Por descripción | NO VERIFICADO |
| ChatGPT, plugin | ZIP de plugin | Propietario o administrador del espacio de trabajo | Por descripción | DOCUMENTADO |

## 3. Instalación

### Claude Code

1. Descomprime el ZIP de skill en `~/.claude/skills/`; debe quedar `~/.claude/skills/formato-md/SKILL.md`.
2. Escribe `/formato-md`. Si no aparece, ejecuta `/reload-skills` o reinicia.

### Codex

1. Descomprime el ZIP de skill en `~/.agents/skills/`.
2. Invoca con `$formato-md` o desde `/skills`. Si no aparece, reinicia Codex.

### claude.ai

1. Activa la ejecución de código en Settings, Capabilities. En Team y Enterprise la habilita el propietario de la organización.
2. Skill: Customize, Skills, botón +, + Create skill, Upload a skill; sube el ZIP de skill.
3. Plugin (planes de pago): Customize, Plugins, Add, Upload plugin; sube el ZIP de plugin.
4. Usa una sola vía. Lo activado en claude.ai puede cargarse también en Claude Code 2.1.273 o posterior con la misma cuenta.

### ChatGPT

1. Skill: Plugins, directorio, pestaña Skills, Add, Upload from your computer. Disponible en Business, Enterprise, Healthcare y Edu según la configuración del espacio de trabajo. La documentación de skills ubica las skills sueltas en la app de escritorio, Codex CLI y la extensión del IDE, sin mencionar la web; la ayuda de ChatGPT no dice dónde funciona una skill subida.
2. Plugin: solo propietarios o administradores, en la web, desde admin.openai.com, Plugins, Add, Upload plugin.
3. Las páginas consultadas no incluyen las cuentas Free ni Plus en la carga de skills.
4. Sin ejecución de scripts, la skill funciona solo con sus instrucciones, sin los controles automáticos.

## 4. Consideraciones de almacenamiento

- Los archivos marcados «solo en línea» en Google Drive no existen en disco; marca la carpeta como «Disponible sin conexión» antes de copiarla.
- No guardes credenciales dentro de la carpeta de la skill.

## 5. Fuentes consultadas

- [Use skills in Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude)
- [Use plugins in Claude](https://support.claude.com/en/articles/13837440-use-plugins-in-claude)
- [Claude Code: skills](https://code.claude.com/docs/en/skills)
- [Skills in ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt)
- [Plugins in ChatGPT](https://help.openai.com/en/articles/20001256-plugins-in-chatgpt)
- [Codex: build skills](https://learn.chatgpt.com/docs/build-skills)
