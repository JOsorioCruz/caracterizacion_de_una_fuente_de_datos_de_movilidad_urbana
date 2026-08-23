# -*- coding: utf-8 -*-
"""Exportación del informe a PDF.

Actividad evaluativa 1 - Ciencia de Datos II, Unidad 1.
Jairo Alonso Osorio Cruz - Universidad de Cartagena.

Convierte entregables/tarea-09_informe.md en un PDF paginado.

No se instaló ninguna dependencia nueva para esto. El proyecto no tiene pandoc ni
weasyprint, así que la conversión usa dos piezas ya presentes en el equipo:

  1. mistune, que llega como dependencia transitiva de nbconvert (que sí está en
     la lista mínima autorizada, vía jupyter), para pasar de Markdown a HTML.
  2. Google Chrome en modo headless, que ya está instalado en el sistema, para
     imprimir ese HTML a PDF.
"""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
from pathlib import Path

import mistune

from cargar_datos import RAIZ

ENTREGABLES = RAIZ / "entregables"
ORIGEN = ENTREGABLES / "tarea-09_informe.md"
HTML = ENTREGABLES / "informe_actividad_1_cdii.html"
PDF = ENTREGABLES / "informe_actividad_1_cdii.pdf"

CHROME = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")

ESTILO = """
@page { size: A4; margin: 20mm 18mm; }
body { font-family: Georgia, 'Times New Roman', serif; font-size: 10.5pt;
       line-height: 1.5; color: #111; text-align: justify; }
h1 { font-size: 17pt; line-height: 1.25; text-align: left; margin-bottom: 4pt;
     border-bottom: 1.5pt solid #333; padding-bottom: 6pt; }
h2 { font-size: 12.5pt; text-align: left; margin-top: 20pt; margin-bottom: 6pt;
     page-break-after: avoid; }
h3 { font-size: 11pt; text-align: left; page-break-after: avoid; }
p { margin: 0 0 8pt 0; orphans: 3; widows: 3; }
blockquote { margin: 10pt 0 10pt 14pt; padding-left: 10pt; border-left: 2pt solid #999;
             font-style: italic; }
hr { border: none; border-top: 0.5pt solid #bbb; margin: 14pt 0; }
em { font-style: italic; }
code { font-family: 'SF Mono', Menlo, monospace; font-size: 9pt; background: #f2f2f2;
       padding: 0 2px; }
a { color: #16437e; text-decoration: none; word-break: break-all; }

/* La tabla del diccionario es densa: tipografía menor y ancho fijo para que no
   se desborde de la caja de página. */
table { width: 100%; border-collapse: collapse; font-family: Helvetica, Arial, sans-serif;
        font-size: 6.5pt; line-height: 1.3; table-layout: fixed; margin: 10pt 0;
        text-align: left; }
th, td { border: 0.4pt solid #bbb; padding: 3pt 4pt; vertical-align: top;
         word-wrap: break-word; overflow-wrap: anywhere; text-align: left; }
th { background: #ececec; font-weight: bold; }
tbody tr:nth-child(even) { background: #fafafa; }
table col:first-child { width: 9%; }

/* Portada: ocupa una página entera y va centrada */
.portada { text-align: center; page-break-after: always; padding-top: 30mm; }
.portada h1 { font-size: 24pt; border: none; padding: 0; margin: 0 0 10pt 0;
              text-align: center; line-height: 1.2; }
.portada h3 { font-size: 13pt; font-weight: normal; font-style: italic; color: #444;
              text-align: center; margin: 0 0 28mm 0; }
.portada p { text-align: center; margin: 0 0 9mm 0; line-height: 1.55; }
.portada strong { display: block; font-size: 9pt; letter-spacing: 0.5pt;
                  text-transform: uppercase; color: #666; font-weight: normal;
                  margin-bottom: 1pt; }
.portada hr { display: none; }
"""


def markdown_a_html(texto: str) -> str:
    texto = re.sub(r"<!--.*?-->", "", texto, flags=re.DOTALL)   # marcas de conteo
    cuerpo = mistune.create_markdown(plugins=["table", "strikethrough"])(texto)
    # Todo lo anterior al primer <h2> es la portada: se envuelve para que ocupe
    # una página completa y fuerce el salto antes de la introducción.
    corte = cuerpo.find("<h2")
    if corte > 0:
        cuerpo = f'<div class="portada">{cuerpo[:corte]}</div>' + cuerpo[corte:]
    return (
        "<!doctype html><html lang='es'><head><meta charset='utf-8'>"
        "<title>Informe - Actividad evaluativa 1</title>"
        f"<style>{ESTILO}</style></head><body>{cuerpo}</body></html>"
    )


def imprimir_pdf(html: Path, pdf: Path) -> None:
    if not CHROME.exists():
        sys.exit(f"No se encontró Chrome en {CHROME}. Exporte el HTML a PDF manualmente.")
    subprocess.run(
        [str(CHROME), "--headless", "--disable-gpu", "--no-sandbox",
         "--no-pdf-header-footer", f"--print-to-pdf={pdf}", html.as_uri()],
        check=True, capture_output=True, timeout=180,
    )


def main() -> None:
    HTML.write_text(markdown_a_html(ORIGEN.read_text(encoding="utf-8")), encoding="utf-8")
    print(f"HTML intermedio: {HTML.relative_to(RAIZ)} ({HTML.stat().st_size / 1024:.0f} KB)")
    imprimir_pdf(HTML, PDF)
    print(f"PDF generado   : {PDF.relative_to(RAIZ)} ({PDF.stat().st_size / 1024:.0f} KB)")

    # El notebook se anexa tal cual, ya ejecutado y con salidas visibles.
    destino = ENTREGABLES / "anexo_exploracion_inicial.ipynb"
    shutil.copy2(RAIZ / "notebooks" / "exploracion_inicial.ipynb", destino)
    print(f"Notebook anexo : {destino.relative_to(RAIZ)} "
          f"({destino.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
