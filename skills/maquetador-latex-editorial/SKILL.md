---
name: "maquetador-latex-editorial"
description: "Compone en LaTeX con calidad editorial (EB Garamond, notas al pie, tablas booktabs, recuadros) un documento Word, PDF o texto, y entrega únicamente el .tex listo para compilar en Overleaf (sin generar el PDF). Usar ante «estilo LaTeX», «calidad editorial», «que parezca libro»."
---

# Maquetador LaTeX editorial

Convierte un documento ya redactado (Word, PDF, Markdown o texto pegado) en un archivo **`.tex`** con acabado de libro académico, listo para compilar en Overleaf con **pdfLaTeX** (motor predeterminado y rápido en Overleaf gratuito) o **XeLaTeX** sin tocar el código fuente. **No genera ni compila el PDF**: entrega únicamente el **`.tex`** (y un **`.zip`** con el `.tex` más las imágenes si el documento incluye figuras).

El usuario no programa y se encarga de compilar el `.tex`: la skill hace todo el trabajo de maquetación en código, y en la respuesta final solo explica en lenguaje llano lo que se hizo y cómo compilar/editar en Overleaf.

## Cuándo usarla

- «Dale calidad editorial», «estilo LaTeX», «que parezca un libro / una publicación académica», «hazlo en LaTeX», «versión para imprimir bonita».
- Reseñas históricas, informes, dictámenes, manuales, capítulos de tesis, ponencias, material didáctico.
- No usarla si el usuario pide un Word editable (eso es docx) ni para láminas o presentaciones.

## Principio rector

**No cambiar el contenido.** Se maqueta lo que existe. Las únicas adiciones permitidas son frases puente mínimas que exige la maquetación (por ejemplo «La tabla 3 lo resume», cuando una tabla flotante se separa de su párrafo). Se informan al usuario en la respuesta. No se inventan datos, fechas ni referencias.

## Flujo

1. **Extraer el contenido.** Docx: `pandoc -t markdown` (y extraer `word/media/*` si contiene figuras). PDF: `pdftotext -layout`. Leerlo completo e identificar portada, secciones, subsecciones, tablas, citas en bloque, recuadros, listas, referencias y el sistema de citas.
2. **Escribir el `.tex`** con la plantilla ligera dual-compatible de abajo (sin `tcolorbox`/TikZ para compilar en ~2–4 s en Overleaf Free), aplicando preventivamente todas las reglas de diseño y de la sección *Trampas conocidas* para que compile limpio al primer intento.
3. **Validar el `.tex` sin compilar PDF.** Revisar rápidamente que no haya entornos `\begin`/`\end` desbalanceados, caracteres sin escapar (`% & # $ _`) ni símbolos Unicode problemáticos (`² × → ° −`). **No ejecutar `pdflatex`/`xelatex` ni generar el PDF**, salvo que el usuario lo pida explícitamente.
4. **Entregar** únicamente el `.tex` con nombre descriptivo (y un `.zip` con el `.tex` + imágenes si existen figuras externas). Si el usuario pide una ruta de entrega específica, guardar allí los archivos.

## Convenciones editoriales

- **Citas:** si hay citas parentéticas de autores `(Autor, año, p. X)`, pasarlas a **notas al pie** de estilo humanístico (primera nota completa + «En adelante se cita como…»; siguientes abreviadas; *Ibid.* solo para la inmediata anterior; referencias finales en APA). En dictámenes o normas con citas legales en línea (`Art. 7 LOAFSP`), conservarlas tal cual para no alterar la lectura jurídica.
- **Tipografía con selector integrado (`\Tipografia`):** **siempre** incluir en el preámbulo el selector `\newcommand{\Tipografia}{...}` con 5 opciones listas para **pdfLaTeX** y **XeLaTeX**: `garamond` (EB Garamond, clásica editorial con serifa; cifras elzevirianas en texto y `\lining` tabular en tablas/montos), `firasans` (Fira Sans, ejecutiva moderna sin serifa), `sourcesans` (Source Sans Pro, institucional limpia sin serifa), `lato` (Lato, corporativa amable sin serifa) y `charter` (XCharter, jurídica/ejecutiva sobria con serifa discreta). Dejar activa `garamond` para obras académicas/libros, o `firasans`/`sourcesans` cuando el usuario pida estilo ejecutivo, administrativo o sin serifa. Versalitas (`\scfont`) para rótulos de tabla, encabezados de página y cabeceras de columna. `\lining` y `\nombreFuente` se adaptan automáticamente a la fuente elegida.
- **Siglos:** en versalita (`\textsc{xix}`).
- **Rayas incisas:** `---texto---`. Rangos con `--`.
- **Comillas:** angulares « » escritas directamente.
- **Ortografía histórica** de las fuentes citadas: respetarla tal cual.
- **Tablas:** `booktabs`, sin líneas verticales, título encima en versalita y fuente debajo en cursiva gris (`\fuente{}`) si consta en el original.
- **Paleta por defecto:** tinta `1F3A5F`, ocre `8A5A19`, papel `F6F1E7`, gris `5A5A5A`. Para documentos de una institución, el usuario puede pedir sus colores.

## Plantilla de preámbulo (rápida y dual: pdfLaTeX + XeLaTeX)

```latex
% !TEX program = pdflatex
\documentclass[11pt,letterpaper,oneside]{article}

% =========================================================================
% SELECTOR DE TIPOGRAFÍA: cambia la palabra entre llaves y pulsa Recompile
%   garamond   -> EB Garamond     (clásica editorial, con serifa)
%   firasans   -> Fira Sans       (ejecutiva moderna, sin serifa)
%   sourcesans -> Source Sans Pro (institucional limpia, sin serifa)
%   lato       -> Lato            (corporativa amable, sin serifa)
%   charter    -> XCharter        (jurídica sobria, serifa discreta)
% =========================================================================
\newcommand{\Tipografia}{garamond}

\usepackage{iftex}
\ifPDFTeX
  \usepackage[utf8]{inputenc}
  \usepackage[T1]{fontenc}
  \usepackage{textcomp}
\fi
\usepackage[spanish,es-noshorthands,es-tabla,es-noquoting]{babel}
\usepackage{etoolbox}
\newcommand{\scfont}{\scshape}
\newcommand{\nombreFuente}{eb garamond}
\newcommand{\lining}{}

\ifdefstring{\Tipografia}{firasans}{%
  \usepackage[sfdefault,lining]{FiraSans}%
  \renewcommand{\nombreFuente}{fira sans}%
}{%
\ifdefstring{\Tipografia}{sourcesans}{%
  \usepackage[default]{sourcesanspro}%
  \renewcommand{\nombreFuente}{source sans pro}%
}{%
\ifdefstring{\Tipografia}{lato}{%
  \usepackage[default]{lato}%
  \renewcommand{\nombreFuente}{lato}%
}{%
\ifdefstring{\Tipografia}{charter}{%
  \usepackage{XCharter}%
  \renewcommand{\nombreFuente}{xcharter}%
}{%
  \usepackage[oldstyle,proportional,semibold]{ebgaramond}%
  \renewcommand{\nombreFuente}{eb garamond}%
  \ifPDFTeX
    \renewcommand{\lining}{\fontfamily{EBGaramond-TLF}\selectfont}%
  \else
    \renewcommand{\lining}{\addfontfeatures{Numbers={Lining,Monospaced}}}%
  \fi
}}}}

\usepackage[protrusion=true]{microtype}
\usepackage{setspace}\setstretch{1.12}
\usepackage[inner=1.3in,outer=1.1in,top=1.1in,bottom=1.1in,headsep=0.32in,footskip=0.45in]{geometry}
\setlength{\parindent}{1.4em}\frenchspacing
\emergencystretch=1.5em
\renewcommand{\topfraction}{0.85}\renewcommand{\textfraction}{0.1}\renewcommand{\floatpagefraction}{0.75}
\widowpenalty=1500 \clubpenalty=1500

\usepackage{xcolor}
\definecolor{tinta}{HTML}{1F3A5F}\definecolor{ocre}{HTML}{8A5A19}
\definecolor{papel}{HTML}{F6F1E7}\definecolor{gris}{HTML}{5A5A5A}

\usepackage{booktabs,tabularx,array}
\newcolumntype{R}{>{\raggedleft\arraybackslash\lining}r}
\newcolumntype{C}{>{\centering\arraybackslash\lining}c}
\newcolumntype{L}{>{\raggedright\arraybackslash}X}
\renewcommand{\arraystretch}{1.18}

\usepackage[font={small},labelfont={sc,color=tinta},textfont={it},labelsep=period,
  justification=raggedright,singlelinecheck=false,skip=4pt]{caption}
\usepackage{enumitem,amssymb}
\setlist{itemsep=2.5pt,topsep=5pt,leftmargin=1.6em}
\setlist[enumerate]{label=\textcolor{ocre}{\arabic*.}}
\setlist[itemize]{label=\textcolor{ocre}{\footnotesize$\blacktriangleright$}}

\usepackage{lettrine}\renewcommand{\LettrineFontHook}{\color{tinta}}
\usepackage{graphicx}\usepackage[section]{placeins}

\usepackage{titlesec}
\titleformat{\section}[block]{\normalfont\Large\color{tinta}}
  {\makebox[2.2em][l]{\color{ocre}\thesection}}{0pt}{}[\vspace{2pt}{\color{ocre}\titlerule[0.5pt]}]
\titlespacing*{\section}{0pt}{2.0\baselineskip}{1.0\baselineskip}
\titleformat{\subsection}[hang]{\normalfont\large\itshape\color{ocre}}{\upshape\thesubsection}{0.8em}{}
\titlespacing*{\subsection}{0pt}{1.3\baselineskip}{0.5\baselineskip}
\newcommand{\seccion}[1]{\phantomsection\section*{#1}\addcontentsline{toc}{section}{#1}\markboth{#1}{#1}}
\newcommand{\subseccion}[1]{\phantomsection\subsection*{#1}\addcontentsline{toc}{subsection}{#1}}

\usepackage{fancyhdr}\pagestyle{fancy}\fancyhf{}
\fancyhead[L]{\small\color{gris}\scfont <institución en minúsculas>}
\fancyhead[R]{\small\color{gris}\itshape <título corto>}
\fancyfoot[C]{\small\color{tinta}\lining\thepage}
\renewcommand{\headrulewidth}{0.3pt}

\usepackage[bottom,hang,flushmargin]{footmisc}
\renewcommand{\footnoterule}{\vspace*{-3pt}{\color{ocre}\rule{0.25\textwidth}{0.4pt}}\vspace*{2.6pt}}
\newenvironment{cita}{\begin{list}{}{\leftmargin=2.2em\rightmargin=2.2em\topsep=6pt}\item\relax\itshape}{\end{list}}

\usepackage{tocloft}
\renewcommand{\cftsecleader}{\cftdotfill{\cftdotsep}}\renewcommand{\cftdotsep}{3}
\cftsetrmarg{3.2em}\cftsetpnumwidth{2.0em}
\renewcommand{\cftsecfont}{\normalfont\color{tinta}}
\renewcommand{\cftsubsecfont}{\normalfont\small\color{gris}}
\renewcommand{\cftsecpagefont}{\normalfont\lining\color{tinta}}
\renewcommand{\cftsubsecpagefont}{\normalfont\small\lining\color{gris}}
\addto\captionsspanish{\renewcommand{\contentsname}{Índice de Contenidos}}

\usepackage[hidelinks]{hyperref}

% Recuadro flotante ligero en LaTeX puro (sin TikZ/tcolorbox para compilar en ~2s en Overleaf Free)
\newsavebox{\recuadrobox}
\newenvironment{recuadro}[2][htbp]{%
  \def\recuadropos{#1}\def\recuadrotit{#2}%
  \begin{figure}[#1]\centering%
  \begin{lrbox}{\recuadrobox}%
  \begin{minipage}{\dimexpr\textwidth-26.2pt\relax}%
  {\scfont\normalsize\color{ocre}\recuadrotit\par\smallskip}%
}{%
  \end{minipage}\end{lrbox}%
  \noindent\textcolor{ocre}{\vrule width 2.2pt}\fboxsep=0pt%
  \colorbox{papel}{\hspace{12pt}\begin{minipage}{\dimexpr\textwidth-26.2pt\relax}\vspace{9pt}\usebox{\recuadrobox}\vspace{9pt}\end{minipage}\hspace{12pt}}%
  \end{figure}%
}
\newcommand{\fuente}[1]{\par\vspace{2pt}{\footnotesize\color{gris}\itshape #1\par}}
```

Para recuadro en portada (sin `tcolorbox`):

```latex
\noindent\fboxsep=0pt\fcolorbox{ocre}{ocre}{%
\textcolor{ocre}{\vrule width 2.5pt}%
\colorbox{white}{\hspace{14pt}\begin{minipage}{\dimexpr0.92\textwidth-31pt\relax}\vspace{10pt}\raggedright\small\color{tinta}
<texto del aviso>
\vspace{10pt}\end{minipage}\hspace{14pt}}%
}
```

Estructura del cuerpo:

1. Portada en `titlepage` con `\pagecolor{papel}` (restaurar con `\nopagecolor`).
2. Página de epígrafe, opcional, solo si el texto ofrece una cita breve que lo merezca.
3. `\tableofcontents` en página propia (`\thispagestyle{empty}`).
4. `\clearpage\setcounter{page}{1}`.
5. Primera sección con `\lettrine[lines=3]{T}{oda institución}`.
6. Tablas en `table[htbp]`.
7. Recuadros con `\begin{recuadro}[htbp]{título}`.
8. Referencias con sangría francesa (`\hangindent=1.6em\hangafter=1`).
9. `\FloatBarrier` antes del colofón final: `{\scfont\footnotesize\color{gris}compuesto en \nombreFuente{} con \LaTeX}`.

## Trampas conocidas (aprendidas en la práctica)

- **Overleaf Free expira con `XeLaTeX` + `tcolorbox[most]`:** `tcolorbox[most]` carga todo TikZ/PGF y sobrepasa el límite de tiempo de compilación gratuito de Overleaf. Usar siempre **pdfLaTeX** con `\usepackage[oldstyle,proportional,semibold]{ebgaramond}` y el entorno ligero `\recuadro` en LaTeX puro: mantiene la misma estética y compila en ~2–4 segundos.
- **Si usas XeLaTeX igualmente:** `microtype` con `expansion=true` rompe XeLaTeX (usar solo `protrusion=true`), y nunca usar el nombre del sistema `EB Garamond` sino `ebgaramond.sty` o `Extension=.otf`.
- **Símbolos Unicode sueltos en `pdfLaTeX`:** convertir `²` $\to$ `\textsuperscript{2}`, `×` $\to$ `$\times$`, `→` $\to$ `$\to$`, `°` $\to$ `N\textsuperscript{o}`, y el signo menos Unicode `−` (U+2212) $\to$ `-` ASCII.
- **Marcadores PDF (`hyperref`):** usar `\phantomsection` antes de `\addcontentsline` en `\seccion` / `\subseccion`, y `\texorpdfstring{N\textsuperscript{o}}{N.º}` cuando aparezcan superíndices en títulos.
- **No usar `[H]` (paquete `float`):** deja huecos enormes. Usar `[htbp]` con `placeins[section]`, y `\clearpage` antes de una sección cuyo contenido sea casi solo una tabla larga.
- **Tablas de anexo de 1 página:** evitar `longtable` si el anexo cabe ajustando anchos y `\arraystretch` (p. ej. `1.05`); `longtable` suele empujar el colofón a una página vacía adicional. Poner `\FloatBarrier` antes del colofón.
- **Títulos huérfanos y cifras largas:** anteponer `\filbreak` a subsecciones breves para no dejar títulos sueltos al pie; activar `\emergencystretch=1.5em` para que montos con `\lining` no generen `Overfull \hbox`.
- **Índice con títulos largos:** configurar `\cftsetrmarg{3.2em}` y `\cftsetpnumwidth{2.0em}` para que el texto haga salto de línea antes del número de página.
- **Recuadros:** no poner `\footnote` dentro de un recuadro flotante; escribir la cita en línea, `\hfill{\small(Autor, p. X)}`.
- **`widowpenalty`/`clubpenalty` a 10000** provocan saltos prematuros: usar `1500`.
- **Columnas estrechas en versalita** cortan palabras («prima-ria»): ensanchar la columna y usar `\raggedright`.
- **Escapar** `% & # $ _` del texto fuente.

## Respuesta al usuario

Breve y en lenguaje llano. Debe decir:

- Qué cambió en el diseño (tipografía activa, notas al pie, tablas, recuadros), en una lista corta.
- Que el archivo incluye el selector `\Tipografia` al inicio para cambiar entre `garamond`, `firasans`, `sourcesans`, `lato` y `charter` modificando una sola palabra y pulsando **Recompile**.
- Qué frases puente se añadieron, si hubo alguna.
- Cómo editar en **Overleaf**:
  1. **Nuevo proyecto → Subir proyecto** con el `.zip` (o **Proyecto en blanco** y subir el `.tex` junto con todas las imágenes).
  2. El compilador predeterminado (**pdfLaTeX**) ya funciona directo; si se usaba otro, en **Menú → Compilador** elegir **pdfLaTeX** y verificar el **Main document**.
  3. Pulsar **Recompile**.
- Que el texto se edita directamente entre los comandos, y que no debe tocar lo que empieza con `\` si no sabe qué hace.
