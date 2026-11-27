#!/usr/bin/env python3
"""Genera el sitio estático a partir de contenido/*.md.

Uso:  pip install markdown && python3 build.py
Cada unidad es un archivo contenido/unidad-NN.md con una cabecera
(numero, titulo, subtitulo, resumen) y el texto en Markdown.
"""
import re, html, pathlib, markdown
from markdown.extensions.toc import slugify_unicode

RAIZ = pathlib.Path(__file__).parent
PROGRAMA = [
    (0, "Escribir y hablar", "Por qué la escritura se aprende", "Qué comparten la escritura y la oralidad, en qué contrastan y qué exige cada contraste."),
    (1, "La oración", "Estructura y tipos", "Analizar cualquier oración y saber por qué falla."),
    (2, "La puntuación", "Sintaxis y sentido", "Puntuar por sintaxis y sentido, no por respiración."),
    (3, "El párrafo", "Unidad y desarrollo", "Unidad, desarrollo y extensión."),
    (4, "Cohesión", "Conectores y referencia", "Conectores, referencia y progresión de la información."),
    (5, "Registro y estilo académico", "La voz del texto", "Precisión léxica, nominalización, impersonalidad y modalización."),
    (6, "Argumentación", "La estructura del texto", "Afirmación, evidencia y razonamiento."),
    (7, "Las voces ajenas", "Citar y posicionarse", "Cita, paráfrasis, discurso referido y posición propia."),
    (8, "Revisión", "Reescribir por capas", "Un método para reescribir un borrador por capas."),
]

def etiqueta(n):
    return "Apertura" if n == 0 else f"Unidad {n}"

def leer(ruta):
    texto = ruta.read_text(encoding="utf-8")
    meta = {}
    if texto.startswith("---"):
        _, cab, texto = texto.split("---", 2)
        for linea in cab.strip().splitlines():
            k, v = linea.split(":", 1)
            meta[k.strip()] = v.strip()
    return meta, texto

def pagina(titulo, cuerpo, clase=""):
    return f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(titulo)}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,600;1,8..60,400;1,8..60,600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/estilo.css">
</head>
<body class="{clase}">
{cuerpo}
<script src="assets/app.js"></script>
</body>
</html>
"""

def construir_unidad(ruta, disponibles):
    meta, texto = leer(ruta)
    n = int(meta["numero"])
    md = markdown.Markdown(extensions=["tables", "sane_lists", "toc"],
                           extension_configs={"toc": {"slugify": slugify_unicode, "toc_depth": "2-3"}})
    cuerpo = md.convert(texto)
    # tablas con desplazamiento horizontal en pantallas pequeñas
    cuerpo = cuerpo.replace("<table>", '<div class="tabla"><table>').replace("</table>", "</table></div>")
    # el solucionario queda plegado
    cuerpo = re.sub(r'<h3 id="solucionario">Solucionario</h3>(.*?)(?=<h2|\Z)',
                    r'<details class="solucionario" id="solucionario"><summary>Ver el solucionario</summary>\1</details>\n',
                    cuerpo, flags=re.S)
    # casillas de las listas de control
    cuerpo = re.sub(r'<li>\[ \] (.*?)</li>',
                    r'<li class="tarea"><label><input type="checkbox"> <span>\1</span></label></li>', cuerpo, flags=re.S)
    # cada sección h2 en su <section>
    partes = re.split(r'(?=<h2 )', cuerpo)
    cuerpo = "".join(f"<section>{p}</section>" if p.startswith("<h2") else p for p in partes)

    indice = ""
    for t in md.toc_tokens:
        hijos = "".join(f'<li><a href="#{h["id"]}">{h["name"]}</a></li>' for h in t["children"] if h["id"] != "solucionario")
        indice += f'<li><a href="#{t["id"]}">{t["name"]}</a>' + (f"<ol>{hijos}</ol>" if hijos else "") + "</li>"

    ant = f'<a class="ant" href="unidad-{n-1:02d}.html">← {etiqueta(n-1)}</a>' if (n - 1) in disponibles else "<span></span>"
    sig = f'<a class="sig" href="unidad-{n+1:02d}.html">{etiqueta(n+1)} →</a>' if (n + 1) in disponibles else ('<span></span>' if n == PROGRAMA[-1][0] else '<span class="pronto">La unidad siguiente está en preparación</span>')
    contenido = f"""<div class="progreso"><span id="barra"></span></div>
<header class="barra-sup">
  <a class="marca" href="index.html">Lenguaje</a>
  <span class="donde">{etiqueta(n)} · {html.escape(meta["titulo"])}</span>
  <button id="abrir-indice" aria-controls="indice" aria-expanded="false">Índice</button>
</header>
<div class="marco">
  <nav id="indice" aria-label="Índice de la unidad"><p class="rotulo">En esta unidad</p><ol>{indice}</ol></nav>
  <main>
    <header class="portada-unidad">
      <p class="rotulo">{etiqueta(n)}</p>
      <h1>{html.escape(meta["titulo"])}</h1>
      <p class="sub">{html.escape(meta.get("subtitulo", ""))}</p>
      <p class="resumen">{html.escape(meta.get("resumen", ""))}</p>
    </header>
    <article>{cuerpo}</article>
    <footer class="pie-unidad">{ant}<a href="index.html">Programa</a>{sig}</footer>
  </main>
</div>"""
    (RAIZ / f"unidad-{n:02d}.html").write_text(
        pagina(f'{meta["titulo"]} · {etiqueta(n)} · Lenguaje', contenido, "unidad"), encoding="utf-8")

def construir_portada(disponibles):
    filas = ""
    for n, titulo, sub, desc in PROGRAMA:
        if n in disponibles:
            filas += f'<li><a href="unidad-{n:02d}.html"><span class="num">{n:02d}</span><span class="txt"><strong>{titulo}</strong><em>{sub}</em><span>{desc}</span></span><span class="ir">Leer →</span></a></li>'
        else:
            filas += f'<li class="pendiente"><div><span class="num">{n:02d}</span><span class="txt"><strong>{titulo}</strong><em>{sub}</em><span>{desc}</span></span><span class="ir">En preparación</span></div></li>'
    contenido = f"""<main class="portada">
  <header>
    <p class="rotulo">Curso de escritura</p>
    <h1>Lenguaje</h1>
    <p class="lema">De la oración al texto: un repaso a fondo de la gramática y la redacción que sostienen la escritura académica.</p>
  </header>
  <section class="sobre">
    <p>El curso tiene una apertura y ocho unidades. La apertura explica por qué la escritura exige lo que exige; las unidades van de la oración, la unidad más pequeña con sentido completo, a la revisión de un borrador entero. La terminología sigue la <i>Nueva gramática de la lengua española</i> (RAE-ASALE), con las equivalencias tradicionales cuando difieren.</p>
    <p>Cada unidad tiene la misma forma: los conceptos con su nombre técnico, ejemplos tomados de la prosa de ciencias sociales y artes, los errores característicos y ejercicios con solucionario.</p>
  </section>
  <h2 class="rotulo">Programa</h2>
  <ol class="programa">{filas}</ol>
  <footer><p>Carlos Zevallos Trigoso · <a href="https://github.com/CarlosZevallosTrigoso/lenguaje">código y fuentes</a></p></footer>
</main>"""
    (RAIZ / "index.html").write_text(pagina("Lenguaje · Curso de escritura", contenido, "inicio"), encoding="utf-8")

if __name__ == "__main__":
    rutas = sorted((RAIZ / "contenido").glob("unidad-*.md"))
    disponibles = {int(leer(r)[0]["numero"]) for r in rutas}
    for r in rutas:
        construir_unidad(r, disponibles)
    construir_portada(disponibles)
    print(f"{len(rutas)} unidad(es) generadas")
