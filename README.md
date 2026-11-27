# Lenguaje

Curso de escritura con una apertura (`unidad-00`) y ocho unidades, de la oración al texto. Sitio estático pensado para GitHub Pages.

## Estructura

- `contenido/unidad-NN.md`: el texto de cada unidad en Markdown, con una cabecera (`numero`, `titulo`, `subtitulo`, `resumen`).
- `build.py`: genera `index.html` y `unidad-NN.html` a partir del contenido.
- `assets/`: hoja de estilo y script del índice.

## Generar el sitio

```
pip install markdown
python3 build.py
```

Los HTML generados se guardan en la raíz y se versionan, de modo que Pages los sirve sin pasos adicionales.

## Publicar

En GitHub: Settings → Pages → Source: *Deploy from a branch* → rama `main`, carpeta `/ (root)`.
