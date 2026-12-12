# Compatibilidad por plataforma

Estado de cada destino según la documentación oficial consultada el 2026-11-10 y según la evidencia propia. Documentar que algo debería funcionar no equivale a haberlo ejecutado: cada fila indica la evidencia.

## Contenido

1. Estados permitidos
2. Matriz de compatibilidad
3. Instalación y activación por entorno
4. Archivo de instrucciones del agente por herramienta
5. Funciones que requieren herramientas o permisos
6. Pendiente de verificar
7. Fuentes consultadas

## 1. Estados permitidos

- NATIVA CONFIRMADA: la documentación oficial describe el mecanismo.
- POR PAQUETE: requiere un paquete o adaptación específica.
- COPIAR Y PEGAR: sin soporte nativo confirmado; se usa `adapters/copiar-pegar.md`.
- NO VERIFICADA: sin evidencia suficiente.
- Validación: PROBADO (ejecutado en esa plataforma), REVISADO SIN EJECUTAR, PENDIENTE.

## 2. Matriz de compatibilidad

Ninguna fila está PROBADA en su plataforma: esta sesión no tuvo acceso a las aplicaciones de destino. La disponibilidad efectiva en la cuenta de Diego solo se comprueba al instalar.

| Destino | Compatibilidad | Mecanismo | Requisitos documentados | Validación |
| --- | --- | --- | --- | --- |
| Claude Code (terminal) | Nativa confirmada | Carpeta `~/.claude/skills/<nombre>/` o `.claude/skills/` del proyecto; también como skill de la cuenta de claude.ai, sincronizada | Sincronización desde la cuenta requiere iniciar sesión con la cuenta y Claude Code v2.1.273 o posterior; no sincroniza con clave de API ni con Bedrock | Revisado sin ejecutar |
| Claude web (claude.ai) | Nativa confirmada | Personalizar > Skills > Crear skill > Subir una skill (ZIP con la carpeta como raíz) | Planes Free, Pro, Max, Ultra, Team, Enterprise; ejecución de código habilitada | Revisado sin ejecutar |
| Claude desktop | No verificada para skills sueltas | El artículo de ayuda consultado no trata las apps de escritorio; la guía oficial indica Personalizar > Skills «en claude.ai o la app de escritorio» | Igual que claude.ai | Pendiente |
| Codex web | No verificada | La documentación consultada no cita Codex web | — | Pendiente |
| Codex desktop | Nativa confirmada (con matiz) | Skills de usuario en `~/.agents/skills`; la documentación menciona Codex dentro de la app de escritorio de ChatGPT | Plan no indicado en la página consultada | Revisado sin ejecutar |
| Codex terminal | Nativa confirmada | `$HOME/.agents/skills` (usuario), `.agents/skills` del repositorio, `/etc/codex/skills` (admin); invocación `/skills` o `$nombre` | Reiniciar Codex tras cambios de configuración | Revisado sin ejecutar |
| ChatGPT web | Por paquete | Skills incluidas en un plugin disponibles en Chat y Work en web, escritorio y móvil | Plan no indicado en la página consultada | Pendiente |
| ChatGPT desktop | Nativa confirmada (con matiz) | Skills sueltas en la app de escritorio; invocación con `@`; también por plugin | Plan no verificado: el artículo de ayuda de ChatGPT no se pudo leer | Pendiente |
| DeepSeek (app o web de chat) | Copiar y pegar | No se encontró soporte de skills en el producto de chat | — | Revisado sin ejecutar |
| DeepSeek Harness (`dsh`, agente de terminal) | Nativa según fuente secundaria | `~/.agents/skills` o `<proyecto>/.agents/skills`; descubrimiento no recursivo; reiniciar y usar `/` | Fuente: blog de terceros, no documentación oficial de DeepSeek | Pendiente |

Observaciones:

- Las skills personalizadas no se sincronizan entre superficies de Claude: lo subido a claude.ai no está en la API ni en Claude Code salvo la sincronización de cuenta descrita arriba.
- Un ZIP de skill suelta para claude.ai debe contener la carpeta `dsrz-arquitectura/` como nivel superior; un `SKILL.md` en la raíz del ZIP no se reconoce. El paquete de plugin que genera `_tools/sync-skills.sh` es otro formato: no es válido para la pantalla de skill suelta.
- DeepSeek: antes de afirmar compatibilidad hay que identificar el producto. Chat de DeepSeek (web y app): sin skills confirmadas, usa copiar y pegar. DeepSeek Harness y Deep Code (herramienta de terceros listada por DeepSeek) leen `SKILL.md`; confirma la ruta en su documentación actual.

## 3. Instalación y activación por entorno

Marca dónde se hace cada acción: «en la app» o «en la terminal».

| Entorno | Pasos |
| --- | --- |
| Claude Code (terminal) | Terminal: copia la carpeta `dsrz-arquitectura/` a `~/.claude/skills/`. App: abre Claude Code en cualquier proyecto y describe la tarea, o escribe `/dsrz-arquitectura`. Si la skill llega como plugin, el nombre puede llevar prefijo (ver README del catálogo) |
| Claude web / desktop | App: Personalizar > Skills > «+» > Crear skill > Subir una skill; sube el ZIP con la carpeta como raíz; activa el interruptor. El empaquetado de skill suelta lo arma Diego a mano según `AGENTS.md` del taller |
| Codex (terminal y escritorio) | Terminal: copia la carpeta a `~/.agents/skills/` (lo hace `_tools/sync-skills.sh`). Codex: `/skills` o `$dsrz-arquitectura`. Reinicia Codex si no la detecta |
| ChatGPT | App: skills por plugin (ZIP de plugin subido a mano desde Complementos) o skill suelta en la app de escritorio con `@dsrz-arquitectura`; la ayuda oficial describe análisis de seguridad al subir y posibles estados de revisión |
| DeepSeek chat | Sin instalación: pega `adapters/copiar-pegar.md` como primer mensaje de una conversación o como instrucción del proyecto si el producto la ofrece |

## 4. Archivo de instrucciones del agente por herramienta

| Herramienta | Archivo | Estado |
| --- | --- | --- |
| Claude Code | `CLAUDE.md` (puede importar `AGENTS.md` con `@AGENTS.md`) | Convención usada y probada en el taller de skills de Diego; no re-verificada en documentación oficial en esta sesión |
| Codex | `AGENTS.md` | Igual; no re-verificada en esta sesión |
| ChatGPT y DeepSeek chat | Sin lectura automática de archivos de proyecto confirmada | Pega el contenido relevante o adjúntalo; no supongas que lo leerá solo |

Regla: no afirmes a Diego que una herramienta leerá automáticamente un archivo si no está en esta tabla como confirmado.

## 5. Funciones que requieren herramientas o permisos

| Función | Requiere |
| --- | --- |
| Hacer preguntas con opciones | Herramienta de preguntas del entorno; si no existe, pregunta en texto |
| Crear carpetas y archivos | Acceso de escritura al destino y solicitud de Diego |
| Inspeccionar el destino | Acceso de lectura |
| Validar el Markdown creado | `dsrz-optimd` si está disponible; si no, revisión manual y se declara |
| Claude web | Ejecución de código habilitada |
| Chat sin archivos (ChatGPT, DeepSeek chat) | No crea archivos: entrega los textos para guardar manualmente |

## 6. Pendiente de verificar

1. Plan requerido y existencia de skills sueltas en ChatGPT (artículo de ayuda de OpenAI no accesible en esta sesión).
2. Skills en Codex web.
3. Si Claude desktop expone Personalizar > Skills como claude.ai.
4. Documentación oficial de DeepSeek Harness (solo fuente de terceros).
5. Reconocimiento real de la skill en cada plataforma al instalar.

## 7. Fuentes consultadas

- Anthropic, Using Skills in Claude: https://support.claude.com/en/articles/12512180-using-skills-in-claude
- Anthropic, Agent Skills overview: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview
- Anthropic, Create custom skills: https://claude.com/docs/skills/how-to
- OpenAI, Build skills (Codex y ChatGPT): https://learn.chatgpt.com/docs/build-skills
- DeepSeek, lista de agentes (Deep Code): https://github.com/deepseek-ai/awesome-deepseek-agent/blob/main/docs/deepcode.md
- BibiGPT, DeepSeek Harness (fuente de terceros): https://bibigpt.co/en/blog/posts/deepseek-harness-agent-skills-compatible
- No accesibles en esta sesión: `code.claude.com/docs/en/skills`, `developers.openai.com/codex/skills`, `help.openai.com/en/articles/20001066`.
