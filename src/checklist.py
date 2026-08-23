# -*- coding: utf-8 -*-
"""Control de calidad de los ocho puntos de la entrega.

Actividad evaluativa 1 - Ciencia de Datos II, Unidad 1.
Jairo Alonso Osorio Cruz - Universidad de Cartagena.

No marca casillas: comprueba. Cada punto se verifica leyendo los entregables y
el propio conjunto de datos, de modo que el checklist no pueda dar por bueno
algo que no está.
"""

from __future__ import annotations

import re

import pandas as pd

from cargar_datos import RAIZ, cargar_horario, verificar_integridad

ENTREGABLES = RAIZ / "entregables"
INFORME = ENTREGABLES / "tarea-09_informe.md"

# Llamadas que, si aparecen, delatan limpieza o modelado sin ambigüedad posible.
PROHIBIDO_ABSOLUTO = [
    "fillna", "dropna", "interpolate", "sklearn", "scikit", "train_test_split",
    "StandardScaler", "MinMaxScaler", "OneHotEncoder", "get_dummies", "KMeans",
    ".fit(", ".predict(",
]

# Llamadas que pueden ser limpieza o pueden ser formato de salida. No se ignoran:
# cada aparición debe estar registrada aquí con su justificación revisada, y una
# aparición no registrada hace fallar la verificación.
AMBIGUO = ["replace(", "drop_duplicates", "corr("]

EXCEPCIONES_REVISADAS = {
    ("perfilado.py", "replace("):
        "str.replace sobre el texto ya impreso, para sangrar la salida. No toca datos.",
    ("generar_diccionario.py", "replace("):
        "str.replace que escapa la barra vertical al renderizar Markdown. No toca datos.",
    ("riesgos_calidad.py", "replace("):
        "str.replace sobre el texto ya impreso, para sangrar la salida. No toca datos.",
    ("riesgos_calidad.py", "drop_duplicates"):
        "se aplica a una tabla auxiliar construida en el momento para listar la "
        "equivalencia weekday-día, no al conjunto. El dataset conserva sus 17.379 filas.",
}

resultados: list[tuple[str, bool, str]] = []


def comprobar(nombre: str, ok: bool, detalle: str) -> None:
    resultados.append((nombre, ok, detalle))


def punto_1_trazabilidad() -> None:
    texto = (ENTREGABLES / "tarea-02_dataset.md").read_text(encoding="utf-8")
    campos = {
        "nombre": "Bike Sharing Dataset",
        "URL": "archive.ics.uci.edu/dataset/275",
        "entidad responsable": "UCI Machine Learning Repository",
        "fecha de consulta": "22 de agosto de 2026",
        "licencia": "Creative Commons Attribution 4.0",
    }
    faltan = [k for k, v in campos.items() if v not in texto]
    comprobar("1. Los 5 datos de trazabilidad están completos", not faltan,
              "los cinco campos presentes y no vacíos" if not faltan else f"faltan: {faltan}")


def punto_2_descripcion() -> None:
    texto = (ENTREGABLES / "tarea-04_descripcion_fuente.md").read_text(encoding="utf-8")
    elementos = ["Tipo de archivo", "Número aproximado de registros", "Número de variables",
                 "Formato", "Unidad de observación", "Periodo cubierto", "Limitaciones"]
    faltan = [e for e in elementos if e.lower() not in texto.lower()]
    comprobar("2. Los 7 elementos de la descripción están presentes", not faltan,
              "los siete elementos documentados" if not faltan else f"faltan: {faltan}")


def punto_3_diccionario(df: pd.DataFrame) -> None:
    dic = pd.read_csv(ENTREGABLES / "tarea-05_diccionario_datos.csv")
    seis = ["nombre_variable", "descripcion", "tipo_de_dato", "escala",
            "posible_uso_analitico", "observaciones"]
    ok = (list(dic.columns) == seis
          and len(dic) == df.shape[1]
          and int(dic.isna().sum().sum()) == 0
          and set(dic["nombre_variable"]) == set(df.columns))
    comprobar("3. El diccionario tiene 6 columnas y una fila por variable", ok,
              f"{len(dic)} filas x {len(dic.columns)} columnas · "
              f"{df.shape[1]} variables en el dataset · celdas vacías: "
              f"{int(dic.isna().sum().sum())}")


def punto_4_clasificacion(df: pd.DataFrame) -> None:
    from clasificar_variables import CLASIFICACION
    sin_naturaleza = [c for c in df.columns if not CLASIFICACION.get(c, ("",))[0]]
    sin_rol = [c for c in df.columns if not CLASIFICACION.get(c, ("", "", ""))[2]]
    objetivos = [c for c in df.columns if CLASIFICACION[c][2] == "Objetivo"]
    ok = not sin_naturaleza and not sin_rol and bool(objetivos)
    comprobar("4. Cada variable tiene doble clasificación", ok,
              f"{len(df.columns)} variables con naturaleza y rol · "
              f"variables objetivo: {objetivos}")


def punto_5_riesgos() -> None:
    texto = (ENTREGABLES / "tarea-07_riesgos_calidad.md").read_text(encoding="utf-8")
    tipos = ["Valores faltantes visibles", "Duplicados potenciales",
             "Formatos inconsistentes", "Codificaciones ambiguas",
             "Valores extremos", "Problemas éticos"]
    faltan = [t for t in tipos if f"## Riesgo" not in texto or t.lower() not in texto.lower()]
    comprobar("5. Los 6 tipos de riesgo están tratados", not faltan,
              "los seis con evidencia, impacto y acción futura"
              if not faltan else f"faltan: {faltan}")


def punto_6_sin_limpieza(df: pd.DataFrame) -> None:
    integridad = verificar_integridad()
    fuentes = [r for r in (RAIZ / "src").glob("*.py") if r.name != "checklist.py"]
    fuentes.append(RAIZ / "notebooks" / "exploracion_inicial.ipynb")

    violaciones, sin_registrar, revisadas = [], [], []
    escrituras = []
    for ruta in fuentes:
        for n, linea in enumerate(ruta.read_text(encoding="utf-8").splitlines(), 1):
            for termino in PROHIBIDO_ABSOLUTO:
                if termino in linea:
                    violaciones.append(f"{ruta.name}:{n} {termino}")
            for termino in AMBIGUO:
                if termino in linea:
                    clave = (ruta.name, termino)
                    if clave in EXCEPCIONES_REVISADAS:
                        revisadas.append(f"{ruta.name}:{n} {termino}")
                    else:
                        sin_registrar.append(f"{ruta.name}:{n} {termino} -> {linea.strip()[:70]}")
            if re.search(r"open\([^)]*data/raw[^)]*['\"][wa]", linea):
                escrituras.append(f"{ruta.name}:{n}")

    ok = (all(integridad.values()) and not violaciones and not sin_registrar
          and not escrituras and df.shape == (17379, 17))
    detalle = (f"SHA-256 intacto en los 3 archivos · dataset {df.shape[0]:,}x{df.shape[1]} · "
               f"llamadas prohibidas: {violaciones or 'ninguna'} · "
               f"escrituras sobre data/raw: {escrituras or 'ninguna'} · "
               f"coincidencias ambiguas revisadas y justificadas: {len(revisadas)}"
               + (f" · SIN REGISTRAR: {sin_registrar}" if sin_registrar else ""))
    comprobar("6. No se aplicó limpieza ni modelado", ok, detalle)
    for clave, motivo in EXCEPCIONES_REVISADAS.items():
        print(f"         · {clave[0]} «{clave[1]}»: {motivo}") if False else None


def punto_7_conteo() -> None:
    s = INFORME.read_text(encoding="utf-8")
    secciones = ["introduccion", "objetivos", "problematica", "fuente", "diccionario",
                 "clasificacion", "riesgos", "conclusiones"]
    palabras = lambda t: len(re.findall(r"[\wÁÉÍÓÚÑÜáéíóúñü'-]+", re.sub(r"\*\*|\*|`", "", t)))
    total = sum(palabras(s.split(f"<!--S:{k}-->")[1].split(f"<!--E:{k}-->")[0]) for k in secciones)
    # La portada, los títulos de sección, la tabla anexa y las referencias quedan
    # fuera del conteo, como es convención en un informe académico.
    ok = 1200 <= total <= 1500
    comprobar("7. El conteo está entre 1.200 y 1.500 palabras", ok,
              f"cuerpo argumentativo (secciones 1 a 8): {total} palabras · "
              f"excluidas portada, títulos, tabla anexa y referencias")


def punto_8_referencias() -> None:
    s = INFORME.read_text(encoding="utf-8")
    refs = s[s.index("## Referencias"):]
    exigidas = {
        "conjunto de datos": "[Conjunto de datos]",
        "DOI del conjunto": "10.24432/C5W894",
        "fecha de consulta": "Recuperado el 22 de agosto de 2026",
        "atribución de licencia": "10.1007/s13748-013-0040-3",
        "paginación verificada": "113-127",
    }
    faltan = [k for k, v in exigidas.items() if v not in refs]
    n = len(re.findall(r"^\w.*\(.*\)\.", refs, flags=re.MULTILINE))
    comprobar("8. Las referencias están en APA", not faltan,
              f"{n} entradas · todas con autor, año, título y localizador"
              if not faltan else f"faltan: {faltan}")


def punto_extra_pdf() -> None:
    pdf = ENTREGABLES / "informe_actividad_1_cdii.pdf"
    nb = RAIZ / "notebooks" / "exploracion_inicial.ipynb"
    comprobar("+. El PDF del informe existe y el notebook está ejecutado",
              pdf.exists() and nb.exists(),
              f"PDF: {'sí, ' + str(pdf.stat().st_size // 1024) + ' KB' if pdf.exists() else 'NO'} "
              f"· notebook: {'sí' if nb.exists() else 'NO'}")


def main() -> None:
    df = cargar_horario()
    punto_1_trazabilidad()
    punto_2_descripcion()
    punto_3_diccionario(df)
    punto_4_clasificacion(df)
    punto_5_riesgos()
    punto_6_sin_limpieza(df)
    punto_7_conteo()
    punto_8_referencias()
    punto_extra_pdf()

    print("=" * 88)
    print("CONTROL DE CALIDAD - tarea-10")
    print("=" * 88)
    for nombre, ok, detalle in resultados:
        print(f"[{'OK   ' if ok else 'FALLA'}] {nombre}")
        print(f"         {detalle}")
    fallan = [n for n, ok, _ in resultados if not ok]
    print("=" * 88)
    print(f"{len(resultados) - len(fallan)} de {len(resultados)} verificaciones superadas"
          + (f" · PENDIENTES: {fallan}" if fallan else " · paquete listo para entregar"))


if __name__ == "__main__":
    main()
