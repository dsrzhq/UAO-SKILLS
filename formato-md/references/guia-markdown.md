# DSRZ | Guía de Markdown para agentes

**Propósito:** escribir documentos Markdown claros, portables y verificables.

**Uso:** aplica esta guía al crear o revisar archivos `.md` para personas, agentes y equipos técnicos. Elige primero el renderizador y su dialecto. Si son desconocidos, usa el subconjunto portable descrito aquí.

**Autoridad:** las reglas de sintaxis que se presentan como estándar proceden de las tres guías citadas al final. Las recomendaciones editoriales se identifican como convenciones. Ninguna extensión se considera universal por aparecer aquí.

**Revisión formato-md 1.0.0 (2026-10-10):** esta copia incorpora correcciones marcadas con «[rev. formato-md]». El archivo original no se modificó. El detalle está en la sección 13.

## Contenido

1. Selecciona el dialecto y el renderizador
2. Estructura del documento
3. Código y caracteres literales
4. Enlaces, imágenes y HTML
5. Extensiones: confirmar antes de usar
6. Hacks y soluciones de compromiso
7. Convenciones editoriales para agentes
8. Flujo para crear, revisar y entregar un `.md`
9. Plantilla mínima reutilizable
10. Errores que suelen romper documentos
11. Checklist de entrega
12. Referencias
13. Registro de revisión formato-md

## 1. Selecciona el dialecto y el renderizador

Markdown es una familia de formatos y procesadores. El mismo fragmento puede producir salidas distintas. Antes de redactar, determina dónde se leerá el archivo y qué procesador lo convertirá.

Registra, cuando se conozcan:

- Producto o herramienta que renderiza el archivo.
- Dialecto o conjunto de extensiones habilitado.
- Soporte de HTML y sanitización de contenido.
- Reglas de enlaces, imágenes y rutas relativas.
- Versión del renderizador, si afecta la entrega.

Si no puedes identificar el procesador, usa encabezados ATX, párrafos separados, énfasis con asteriscos, listas sencillas, citas, fences y enlaces estándar. Evita HTML, tablas, notas al pie, listas de tareas y extensiones de presentación.

**Distinción:** la sintaxis básica del Markdown original tiene mayor aceptación general, aunque conserva diferencias menores. La sintaxis extendida pertenece a lenguajes como CommonMark, GFM, Markdown Extra, MultiMarkdown o R Markdown, o a complementos de procesador. No son intercambiables.

La fuente enumera esos lenguajes como ejemplos de superset. No ofrece una matriz completa de qué procesador soporta cada función; no deduzcas compatibilidad por el nombre del producto.

| Etiqueta | Significado operativo |
| --- | --- |
| Portable | Sintaxis básica recomendada por estas guías; aun así valida el destino. |
| Extensión | Requiere dialecto, procesador o complemento compatible. |
| HTML | Requiere que el procesador permita y no elimine esa etiqueta. |
| Hack | Solución de compromiso; puede fallar en otros destinos. |

## 2. Estructura del documento

### 2.0 Front matter YAML [rev. formato-md]

Un bloque YAML entre dos líneas `---` al inicio del archivo contiene metadatos. No pertenece a CommonMark ni a GFM: lo interpreta la plataforma o el procesador que lee el archivo. Es obligatorio en `SKILL.md` (campos `name` y `description`). Si el destino no lo necesita, no lo incluyas. Tras el front matter, el cuerpo sigue las reglas de esta guía.

```markdown
---
name: ejemplo
description: Qué hace y cuándo se usa.
---
```

### 2.1 Encabezados

Usa de uno a seis signos `#`, seguidos por un espacio. Mantén la jerarquía sin saltos: `#` para el título, `##` para secciones y `###` para subsecciones.

```markdown
# Guía de operación

## Preparación

### Requisitos
```

La guía fuente también muestra encabezados de estilo subrayado con `===` y `---`. Para archivos de agentes, prefiere ATX porque hace explícito el nivel en una sola línea.

**Convención:** deja una línea vacía antes y después de cada encabezado. No dependas de cómo un procesador resuelva `#Sin espacio`.

**Convención [rev. formato-md]:** usa un solo encabezado de nivel 1 por documento (markdownlint MD025) y evita encabezados repetidos dentro de la misma sección.

### 2.2 Párrafos y saltos

Separa párrafos con una línea vacía. No indentes texto normal con espacios o tabuladores: la sangría puede activar otras construcciones.

Un salto dentro del mismo párrafo se puede indicar con dos espacios al final de la línea o con `<br>`. Los espacios finales son invisibles y fáciles de borrar. Usa un párrafo nuevo salvo que la relación del contenido exija conservar el salto.

**Convención [rev. formato-md]:** fuera de ese caso, no dejes espacios al final de línea (markdownlint MD009 admite exactamente dos como salto duro).

```markdown
Primera frase.

Segundo párrafo.
```

La barra invertida al final de línea funciona en algunos lenguajes ligeros, pero las guías no la recomiendan como opción compatible con todos los procesadores.

### 2.3 Énfasis

Usa uno o dos asteriscos para cursiva y negrita. Tres asteriscos aplican ambos estilos cuando el procesador los admite.

```markdown
*término definido*
**acción requerida**
***prioridad crítica***
```

Guiones bajos también pueden marcar énfasis. Para compatibilidad dentro de palabras, las fuentes recomiendan asteriscos: `token**interno**` es preferible a `token__interno__`.

No uses énfasis como sustituto de encabezados ni marques frases completas sin motivo.

### 2.4 Citas

Antepon `>` al texto citado. Para varias líneas o párrafos, repite el signo también en las líneas vacías. Puedes anidar citas con `>>`.

```markdown
> Texto tomado de una fuente.
>
> Segundo párrafo de la cita.
```

Una cita puede contener otros elementos, aunque no todos los procesadores admiten todas las combinaciones. Añade atribución y enlace cuando cites una fuente externa.

### 2.5 Listas

Para listas ordenadas usa números, punto y espacio. Empieza por `1.`; el procesador puede calcular la numeración final. Para listas sin orden, usa `-`, `*` o `+`; elige un solo marcador por lista.

```markdown
1. Inspecciona la fuente.
2. Redacta el cambio.
3. Valida el resultado.

- Requisito principal
- Restricción de salida
```

Anida elementos con sangría coherente. Coloca una línea vacía alrededor de bloques que contengan varios párrafos, citas o sublistas. Mantén cada elemento relacionado con el mismo tema gramatical.

La fuente permite incluir encabezados, citas, código, imágenes y sublistas dentro de listas, con indentación adecuada. Comprueba el renderizado cuando combines construcciones.

No uses `1)` si buscas portabilidad: algunos procesadores aceptan paréntesis como delimitador y otros no.

**[rev. formato-md]** CommonMark admite `.` y `)` como delimitador, con uno a nueve dígitos; la recomendación de portabilidad se mantiene para destinos no confirmados.

Si un elemento sin orden empieza por un número y punto, escápalo para que no inicie una lista ordenada.

```markdown
- Versión 1\.2 del protocolo
```

**Sangría de sublistas [rev. formato-md]:** en CommonMark, la posición del texto tras el marcador determina la sangría necesaria. El contenido anidado se alinea con el primer carácter del texto del elemento padre: dos espacios bajo `- ` y tres bajo `1. ` (cuatro bajo `10. `). Con cuatro o más espacios de sangría relativa, el texto se interpreta como código.

Para sublistas, usa la sangría que documente el procesador de destino. La fuente aconseja experimentar cuando se mezclan bloques dentro de listas; revisa esa combinación en el renderizado real.

### 2.6 Reglas horizontales

Tres o más guiones, asteriscos o guiones bajos en una línea pueden crear una regla horizontal. Añade líneas vacías a su alrededor para evitar que se confunda con otros elementos.

```markdown
---
```

Usa la regla solo para separar secciones de igual nivel. No la uses para simular jerarquía de encabezados.

## 3. Código y caracteres literales

### 3.1 Código en línea

Encierra comandos, rutas, identificadores y fragmentos breves entre acentos graves: `` `git status` ``. Conserva la capitalización y los signos tal como deben copiarse.

Si el fragmento contiene un acento grave, rodéalo con una cantidad mayor de acentos que no aparezca dentro. Puede añadirse un espacio interior cuando el fragmento empieza o termina con acento grave.

### 3.2 Bloques de código

Un bloque indentado usa cuatro espacios en la sintaxis básica. Para documentación de agentes, prefiere cercas de tres o más acentos graves: son más visibles y permiten indicar el lenguaje.

````markdown
```bash
git status --short
```
````

El ejemplo exterior usa cuatro acentos para que sus delimitadores no choquen con los tres del ejemplo interno.

**[rev. formato-md]** En CommonMark y GFM las cercas son sintaxis nativa; solo son extensión respecto del Markdown original. La cerca de cierre debe usar el mismo carácter que la de apertura y ser al menos tan larga (CommonMark, sección 4.5). Indica siempre el lenguaje (markdownlint MD040) y usa `text` cuando no haya uno.

Las cercas y el resaltado por lenguaje son sintaxis extendida en las fuentes. La forma exacta del resaltado depende del renderizador, su lexer y los lenguajes instalados. Si no lo reconoce, el código aún debe seguir siendo legible como texto.

### 3.3 Escapar caracteres

Usa `\` delante de los caracteres que Markdown interpreta como formato cuando deban mostrarse literalmente. Entre ellos están la barra invertida, acentos graves, asterisco, guion bajo, llaves, corchetes, paréntesis, `#`, `+`, `-`, `.`, `!` y `|`.

```markdown
\*esto se muestra entre asteriscos\*
```

**[rev. formato-md]** La lista de la fuente básica es parcial: CommonMark permite escapar cualquier carácter de puntuación ASCII (sección 2.4), incluidos `<`, `>`, `~`, `=` y `$`. Escapa `<` y `>` cuando deban mostrarse literalmente.

No escapes signos sin necesidad. En URLs, rutas y bloques de código, confirma el resultado con el renderizador.

## 4. Enlaces, imágenes y HTML

### 4.1 Enlaces

Usa enlaces con texto descriptivo y destino entre paréntesis. Añade un título opcional entre comillas si aporta contexto útil.

```markdown
[Guía de sintaxis básica](https://www.markdownguide.org/basic-syntax/)
[Repositorio](https://example.org "Código fuente")
```

También se admiten referencias definidas por separado; son útiles cuando una URL se reutiliza. Mantén juntas o fáciles de localizar las definiciones.

```markdown
Consulta la [guía de sintaxis][guia].

[guia]: https://www.markdownguide.org/basic-syntax/ "Referencia principal"
```

La etiqueta visible y la definición pueden llevar formato según el procesador. Usa nombres de referencia legibles y únicos.

URLs y correos pueden convertirse automáticamente en enlaces en algunos procesadores. No dependas del autoenlace. Para desactivarlo, la fuente propone envolver la URL con acentos graves, sujeto al procesador.

No uses “aquí” como único texto enlazado. Comprueba enlaces internos, anclas y rutas relativas tras mover archivos.

### 4.2 Imágenes

Escribe `![descripción](ruta)` y proporciona texto alternativo que explique la información relevante de la imagen. Para enlazar una imagen, envuélvela en un enlace.

```markdown
![Diagrama del flujo de revisión](./imagenes/diagrama-flujo.png)
[![Descripción breve](./imagenes/miniatura.png)](https://example.org/video)
```

La sintaxis básica no define ancho ni alto. Rutas, almacenamiento, carga remota y vista previa dependen de la aplicación. No uses una imagen como único portador de instrucciones.

### 4.3 HTML incrustado

La guía básica documenta HTML como opción, pero el procesador puede restringirlo, escaparlo o sanitizarlo. No lo uses en un documento portable si Markdown cubre el propósito.

```html
<br>
```

Antes de incluir HTML, confirma que el destino lo admite y que las etiquetas requeridas sobreviven a la sanitización. Nunca insertes contenido activo no confiable.

## 5. Extensiones: confirmar antes de usar

### 5.1 Tablas

Las tablas con barras verticales son una extensión. Usa una fila de encabezado y una fila separadora con tres guiones como mínimo por columna.

```markdown
| Estado | Acción |
| --- | --- |
| Listo | Entregar |
| Pendiente | Solicitar evidencia |
```

Algunos procesadores aceptan `:---`, `:---:` o `---:` para alinear columnas. Evita depender de alineación o formato dentro de celdas. Escapa `\|` cuando el texto incluya una barra vertical literal.

No conviertas párrafos largos ni listas extensas en tablas. Revisa ancho y ajuste de texto en PDF o móvil.

### 5.2 Notas al pie y listas de definición

La guía extendida muestra referencias como `[^nota]` con una definición posterior y pares término/definición en listas de definición. Son extensiones; la sintaxis y el soporte cambian según procesador.

Usa enlaces descriptivos o secciones de referencias como alternativa portable. No conviertas cada explicación en una nota al pie.

### 5.3 IDs de encabezado y tabla de contenido

IDs explícitos de encabezado y una tabla de contenido enlazada requieren compatibilidad de anclas. La generación automática de un índice tampoco está disponible en todos los procesadores.

Si el destino no está confirmado, usa una lista de secciones sin anclas o no incluyas un índice enlazado. Si lo incluyes, comprueba el destino exacto de cada enlace después de renderizar.

### 5.4 Tachado y tareas

El tachado `~~texto~~` y las casillas `- [ ] tarea` / `- [x] terminada` son extensiones. Comprueba que la plataforma preserve su significado y estado.

```markdown
- [ ] Revisar los enlaces
- [x] Contar líneas
```

Para un estado crítico, escribe también la palabra “pendiente” o “hecho”; no dependas solo del dibujo de la casilla.

### 5.5 Emoji, resaltado, subíndice y superíndice

La guía extendida presenta emoji pegados o abreviaturas, `==resaltado==`, `H~2~O` y `X^2^`. Son extensiones dependientes del procesador. Los atajos de emoji varían; los caracteres emoji también dependen de fuente y plataforma.

Una tilde puede significar subíndice en una extensión y participar en tachado en otra. No mezcles ambas convenciones sin probar el destino.

Si la distinción es esencial, escribe el significado de manera textual o consulta si se permite HTML `sub`, `sup` o `mark`.

### 5.6 Autoenlace de URLs

Algunos procesadores enlazan URLs sin corchetes. Otros exigen sintaxis explícita. Escribe enlaces descriptivos para que el lector entienda el destino, incluso si el autoenlace funciona.

## 6. Hacks y soluciones de compromiso

Los hacks no forman parte de Markdown básico y no están garantizados. Úsalos solo si el documento necesita la presentación y el destino fue probado.

| Necesidad | Opción de la fuente | Alternativa preferible |
| --- | --- | --- |
| Subrayado | HTML `<ins>` | Reformular; reservar subrayado para enlaces cuando aplique. |
| Sangría de párrafo | Editor, `&nbsp;` repetido | Usar estructura de encabezados o cita. |
| Centrado | `<center>` (deprecado) o CSS | Aceptar alineación normal o diseñar fuera de Markdown. |
| Color | `<font>` (deprecado) o CSS | Etiquetas textuales; no codificar significado solo por color. |
| Comentario oculto | `[nota]: #` | Retirar el texto antes de publicar; probar el procesador. |
| Aviso visual | Cita con emoji y énfasis | Encabezado textual “Nota” o “Advertencia”. |
| Tamaño de imagen | HTML `<img width height>` | Ajustar el recurso original o canal de publicación. |
| Pie de imagen | `<figure>` y `<figcaption>` | Texto en cursiva en la línea siguiente. |
| Video | HTML incrustado | Miniatura enlazada al video o enlace textual. |
| Símbolos | Unicode o entidad HTML | Copiar el carácter, como `π`; confirmar fuente y codificación. |
| Saltos o listas en celdas | `<br>` o etiquetas de lista HTML | Preferir filas simples o mover el contenido fuera de la tabla. |
| Lista dentro de tabla | HTML `<ul><li>` | Reestructurar contenido fuera de la tabla. |

Los caracteres especiales también pueden escribirse directamente en Unicode si la codificación y la fuente los admiten. La guía incluye entidades como `&copy;`, `&reg;`, `&trade;`, `&euro;`, flechas y grados. Usa una entidad solo si el procesador la interpreta correctamente.

No uses `<center>` ni `<font>` como base de una guía: las fuentes los señalan como deprecados. CSS solo sirve cuando el procesador y su hoja de estilo están bajo control.

El comentario `[comentario]: #` puede interpretarse como referencia no utilizada, pero depende del procesador. No lo uses para ocultar secretos, datos personales o contenido que deba borrarse: el texto permanece en el archivo fuente.

Para videos, enlaza una imagen con texto alternativo al destino reproducible. Una miniatura remota puede dejar de existir o no cargar; el enlace textual sigue siendo útil.

La fuente propone una imagen enlazada como alternativa a incrustar video. Para un índice manual, utiliza enlaces a encabezados solo cuando las reglas de generación de IDs del destino estén confirmadas.

## 7. Convenciones editoriales para agentes

Estas son recomendaciones editoriales, no reglas universales de sintaxis:

- Abre con el propósito, alcance y restricciones del documento.
- Formula instrucciones con verbos concretos y condiciones observables.
- Separa hechos, supuestos, límites y decisiones.
- Usa un término estable por concepto; define siglas al primer uso.
- Mantén cada sección enfocada y elimina duplicaciones.
- Incluye ejemplos que puedan copiarse sin depender de contexto omitido.
- Distingue comandos ejecutados de comandos ilustrativos.
- Marca expresamente salidas simuladas o valores de ejemplo.
- Evita frases como “haz lo correcto” sin criterio verificable.
- Explica prioridades cuando dos instrucciones puedan competir.
- Define condiciones de detención y escalamiento para agentes.
- No incluyas credenciales, tokens ni datos sensibles en ejemplos.

Un documento operativo debe permitir que otro agente identifique qué debe hacer, con qué evidencia y cuándo detenerse. Si una decisión cambia seguridad, datos, costo o efectos externos, debe tener responsable y condición de autorización claros.

## 8. Flujo para crear, revisar y entregar un `.md`

1. Identifica lector, objetivo, ubicación y procesador.
2. Revisa instrucciones aplicables, archivos existentes y convenciones del repositorio.
3. Define encabezados antes de redactar y evita niveles omitidos.
4. Redacta en texto plano; separa bloques con líneas vacías.
5. Usa primero sintaxis portable; justifica cada extensión.
6. Añade ejemplos mínimos y etiquétalos como ilustrativos cuando no se ejecutaron.
7. Revisa afirmaciones contra sus fuentes y enlaza referencias pertinentes.
8. Renderiza con el procesador declarado; comprueba tablas, enlaces, listas y código.
9. Inspecciona el archivo fuente, no solo la vista renderizada.
10. Cuenta las líneas físicas con una herramienta si existe un límite.
11. Comprueba rutas, nombres, UTF-8, fences abiertos, referencias rotas y que el archivo termine con un único salto de línea (markdownlint MD047).
12. Guarda con el nombre solicitado y confirma ubicación y estado de validación.

Comandos de revisión local ilustrativos:

```bash
wc -l DSRZ_Guia_Markdown_Agentes.md
file -I DSRZ_Guia_Markdown_Agentes.md
```

El resultado de `wc` depende del sistema respecto al tratamiento de la última línea sin salto. Para un recuento inequívoco, usa `splitlines()` y registra el método. No declares renderizado validado si solo hiciste lectura estática.

## 9. Plantilla mínima reutilizable

```markdown
# {{Título del documento}}

**Propósito:** {{qué resultado habilita este documento}}.

**Alcance:** {{lector, sistema o proceso cubierto}}.

**Renderizador:** {{nombre y versión, o «desconocido; usar subconjunto portable»}}.

## Instrucciones

1. {{Acción observable}}.
2. {{Evidencia que debe registrarse}}.

## Límites

- {{Condición de detención}}.
- {{Escalamiento requerido}}.

## Referencias

- [{{Documento fuente}}]({{./ruta/al/archivo.md}})
```

Adapta la plantilla al caso. Elimina las secciones que no aporten información y sustituye cada marcador `{{...}}` antes de entregar. [rev. formato-md] La versión original no tenía marcadores que sustituir; formato-md los detecta con `mdcheck.py` (W-PLACEHOLDER).

## 10. Errores que suelen romper documentos

- Omitir una línea vacía y unir dos bloques sin intención.
- Usar cuatro espacios al inicio de un párrafo y crear código accidental.
- Abrir una cerca de código y no cerrarla.
- Usar dentro del ejemplo el mismo fence que lo contiene.
- Mezclar marcadores o sangrías dentro de la misma lista.
- Escribir un encabezado con nivel que salta de `##` a `####`.
- Poner texto genérico en enlaces o dejar rutas de imagen rotas.
- Confiar en HTML, CSS o emojis cuando el canal los filtra.
- Asumir que una extensión de un producto está activa en otro.
- Pegar ejemplos de salida sin marcar que son simulados.
- Crear tablas tan anchas que no se leen en el destino.
- Ocultar información en comentarios que siguen visibles en el fuente.

## 11. Checklist de entrega

**[rev. formato-md]** Las casillas `- [ ]` son una extensión (lista de tareas). Si el destino no la confirma, usa una lista simple y escribe «Hecho» o «Pendiente».

- [ ] El propósito y el lector están claros.
- [ ] El renderizador está identificado o se eligió el subconjunto portable.
- [ ] La jerarquía de encabezados es coherente.
- [ ] Párrafos, listas, citas y fences están separados y cerrados.
- [ ] Cada extensión tiene etiqueta y motivo.
- [ ] Los enlaces describen su destino y funcionan.
- [ ] Las imágenes tienen texto alternativo y rutas válidas.
- [ ] Los ejemplos distinguen código literal de salida observada.
- [ ] Las afirmaciones técnicas tienen trazabilidad.
- [ ] La revisión incluyó fuente y renderizado, cuando el renderizador está disponible.
- [ ] El archivo usa UTF-8 y respeta el límite de líneas solicitado.
- [ ] La ubicación y el nombre final se confirmaron.

## 12. Referencias

Las reglas y ejemplos de sintaxis proceden de estos documentos. El contenido local es la fuente consultada; los enlaces apuntan a las páginas canónicas de publicación.

- [Basic Syntax | Markdown Guide](https://www.markdownguide.org/basic-syntax/) — estructura y sintaxis básica.
- [Extended Syntax | Markdown Guide](https://www.markdownguide.org/extended-syntax/) — extensiones y notas de disponibilidad.
- [Hacks | Markdown Guide](https://www.markdownguide.org/hacks/) — soluciones de compromiso y dependencias.
- [CommonMark Spec 0.31.2](https://spec.commonmark.org/0.31.2/) — [rev. formato-md] cercas, sangría de listas y escapado.
- [GitHub Flavored Markdown Spec](https://github.github.com/gfm/) — [rev. formato-md] extensiones de GFM.
- [markdownlint, reglas](https://github.com/DavidAnson/markdownlint/blob/main/doc/Rules.md) — [rev. formato-md] MD009, MD025, MD040 y MD047.


**Convenciones editoriales añadidas:** selección explícita del renderizador, texto alternativo descriptivo, estructura operativa de agentes, checklist y flujo de revisión. Estas convenciones organizan la guía; no se atribuyen a las fuentes como sintaxis Markdown.

Revalida las extensiones cuando cambien el procesador o su versión.

## 13. Registro de revisión formato-md

Cambios respecto de `DSRZ_Guia_Markdown_Agentes.md`, que permanece sin modificar:

1. Sección 2.0 nueva: front matter YAML, obligatorio en `SKILL.md`.
2. Secciones 2.1, 2.2 y 8: un solo H1, sin espacios finales y un único salto de línea final (markdownlint MD025, MD009, MD047). Son convenciones editoriales, no sintaxis.
3. Sección 2.5: sangría exacta de sublistas según CommonMark y aclaración sobre el delimitador `)`.
4. Sección 3.2: las cercas de código son sintaxis nativa en CommonMark y GFM; el lenguaje se indica siempre (MD040).
5. Sección 3.3: la lista de caracteres escapables de la fuente básica es parcial.
6. Secciones 9 y 11: la plantilla usa marcadores `{{...}}` que sí pueden sustituirse y detectarse; el checklist avisa de que las casillas son una extensión.
7. Sección 12: se añaden las especificaciones CommonMark y GFM y las reglas de markdownlint como fuentes.

Contraste con el PDF: `DSRZ_Guia_Markdown.pdf` se comparó con el original `.md` mediante extracción de texto. La secuencia de palabras coincide en un 96,8 %; la única diferencia relevante es la portada del PDF. Se usa el `.md` como norma y el PDF como versión de lectura.
