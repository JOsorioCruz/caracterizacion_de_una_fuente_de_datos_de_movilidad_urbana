# -*- coding: utf-8 -*-
"""Clasificación doble de las variables.

Actividad evaluativa 1 - Ciencia de Datos II, Unidad 1.
Jairo Alonso Osorio Cruz - Universidad de Cartagena.

La instrucción 6 del PDF pide clasificar cada variable dos veces:

  (a) por NATURALEZA: cualitativa o cuantitativa; si es cuantitativa, discreta
      o continua. El criterio es el de la Unidad 1, NO el dtype de pandas.
  (b) por ROL analítico frente a la problemática planteada: predictora,
      objetivo o de segmentación.

La clasificación es un juicio del analista, así que se declara explícitamente en
este script; lo que el código calcula son los conteos resumen y el contraste
contra el dtype, que es donde se ve por qué el dtype no sirve como criterio.
"""

from __future__ import annotations

import pandas as pd

from cargar_datos import cargar_horario

# (naturaleza, subtipo, rol, justificación del rol)
CLASIFICACION: dict[str, tuple[str, str, str, str]] = {
    "instant": (
        "Cualitativa", "Nominal (identificador)", "Auxiliar",
        "Índice de registro. No es predictora, ni objetivo, ni criterio de segmentación: "
        "forzarlo a uno de los tres roles sería un error de clasificación. Se declara "
        "explícitamente fuera del análisis.",
    ),
    "dteday": (
        "Cuantitativa", "Discreta", "Segmentación",
        "Permite acotar el análisis a periodos concretos y ordenar la serie. No explica la "
        "demanda por sí misma: lo que explica son los atributos del día que otras columnas "
        "ya recogen.",
    ),
    "season": (
        "Cualitativa", "Nominal cíclica", "Segmentación",
        "Divide el año en cuatro bloques comparables. Su etiquetado defectuoso obliga a usar "
        "el código, no el nombre.",
    ),
    "yr": (
        "Cualitativa", "Nominal dicotómica", "Segmentación",
        "Separa los dos años cubiertos para observar si el patrón de demanda se desplazó.",
    ),
    "mnth": (
        "Cualitativa", "Nominal cíclica", "Segmentación",
        "Segmentación estacional de mayor resolución que season y sin su defecto de etiquetado.",
    ),
    "hr": (
        "Cualitativa", "Ordinal cíclica", "Predictora",
        "Es la condición central de la pregunta orientadora: la franja horaria es el primer "
        "factor que concentra o deprime la demanda.",
    ),
    "holiday": (
        "Cualitativa", "Nominal dicotómica", "Segmentación",
        "Aísla el comportamiento del día festivo frente al ordinario.",
    ),
    "weekday": (
        "Cualitativa", "Nominal cíclica", "Segmentación",
        "Segmenta el patrón semanal. Su código carece de diccionario en la fuente, así que la "
        "lectura depende de la equivalencia establecida por inspección.",
    ),
    "workingday": (
        "Cualitativa", "Nominal dicotómica", "Segmentación",
        "Criterio de segmentación principal: es el que revela que los dos segmentos de usuario "
        "se comportan en sentidos opuestos.",
    ),
    "weathersit": (
        "Cualitativa", "Ordinal", "Predictora",
        "Condición meteorológica en severidad creciente; es una de las tres condiciones que la "
        "pregunta orientadora contrasta contra la demanda.",
    ),
    "temp": (
        "Cuantitativa", "Continua", "Predictora",
        "Condición ambiental asociada al nivel de préstamos.",
    ),
    "atemp": (
        "Cuantitativa", "Continua", "Predictora",
        "Condición ambiental percibida; más cercana que temp a la decisión real del usuario.",
    ),
    "hum": (
        "Cuantitativa", "Continua", "Predictora",
        "Tercera condición ambiental del contraste.",
    ),
    "windspeed": (
        "Cuantitativa", "Continua", "Predictora",
        "Cuarta condición ambiental del contraste.",
    ),
    "casual": (
        "Cuantitativa", "Discreta", "Objetivo",
        "Es la demanda misma, desagregada por segmento de usuario. NO es predictora: usarla "
        "para explicar cnt sería circular, porque cnt la contiene por construcción.",
    ),
    "registered": (
        "Cuantitativa", "Discreta", "Objetivo",
        "Igual que casual: es la magnitud objetivo desagregada, no un factor explicativo.",
    ),
    "cnt": (
        "Cuantitativa", "Discreta", "Objetivo",
        "VARIABLE OBJETIVO PRINCIPAL. Es la magnitud de demanda cuya concentración horaria "
        "se quiere comprender para orientar la decisión operativa.",
    ),
}

ORDEN_ROL = ["Objetivo", "Predictora", "Segmentación", "Auxiliar"]


def tabla(df: pd.DataFrame) -> pd.DataFrame:
    filas = []
    for col in df.columns:
        naturaleza, subtipo, rol, justificacion = CLASIFICACION[col]
        filas.append(
            {
                "variable": col,
                "dtype_pandas": str(df[col].dtype),
                "naturaleza": naturaleza,
                "subtipo": subtipo,
                "rol": rol,
                "justificacion_rol": justificacion,
            }
        )
    return pd.DataFrame(filas)


def resumen(t: pd.DataFrame) -> None:
    print("\n(c) CONTEO RESUMEN POR CATEGORÍA")

    print("\nPor naturaleza:")
    for k, v in t["naturaleza"].value_counts().items():
        print(f"  {k:14s} {v:2d}")

    print("\nDentro de las cuantitativas:")
    cuant = t[t["naturaleza"] == "Cuantitativa"]
    for k, v in cuant["subtipo"].value_counts().items():
        print(f"  {k:14s} {v:2d}   ({', '.join(cuant[cuant['subtipo'] == k]['variable'])})")

    print("\nDentro de las cualitativas:")
    cual = t[t["naturaleza"] == "Cualitativa"]
    for k, v in cual["subtipo"].value_counts().items():
        print(f"  {k:22s} {v:2d}   ({', '.join(cual[cual['subtipo'] == k]['variable'])})")

    print("\nPor rol analítico:")
    for k in ORDEN_ROL:
        sub = t[t["rol"] == k]
        print(f"  {k:14s} {len(sub):2d}   ({', '.join(sub['variable'])})")

    print("\nCruce naturaleza x rol:")
    cruce = pd.crosstab(t["naturaleza"], t["rol"])
    cruce = cruce[[c for c in ORDEN_ROL if c in cruce.columns]]
    print(cruce.to_string())

    print("\nContraste contra el dtype de pandas (por qué el dtype no sirve de criterio):")
    numerico = t["dtype_pandas"].str.startswith(("int", "float"))
    falsos_cuant = t[numerico & (t["naturaleza"] == "Cualitativa")]
    falsos_cual = t[~numerico & (t["naturaleza"] == "Cuantitativa")]
    print(f"  llegan como número pero son CUALITATIVAS : {len(falsos_cuant):2d} "
          f"({', '.join(falsos_cuant['variable'])})")
    print(f"  llegan como texto pero son CUANTITATIVAS : {len(falsos_cual):2d} "
          f"({', '.join(falsos_cual['variable'])})")
    mal = len(falsos_cuant) + len(falsos_cual)
    print(f"  -> guiarse por el dtype clasificaría mal {mal} de {len(t)} variables "
          f"({100 * mal / len(t):.0f} %)")


def verificar_cierre(t: pd.DataFrame, df: pd.DataFrame) -> None:
    print("\nVERIFICACIÓN DEL CRITERIO DE CIERRE")
    completas = t["naturaleza"].ne("").all() and t["rol"].ne("").all()
    print(f"  [{'OK' if completas else 'FALLA'}] las {len(t)} variables tienen naturaleza y rol")
    sub_ok = (t[t["naturaleza"] == "Cuantitativa"]["subtipo"]
              .isin(["Discreta", "Continua"]).all())
    print(f"  [{'OK' if sub_ok else 'FALLA'}] toda cuantitativa está marcada como discreta o continua")
    objetivos = t[t["rol"] == "Objetivo"]["variable"].tolist()
    print(f"  [{'OK' if objetivos else 'FALLA'}] variables objetivo identificadas: {objetivos}")
    print(f"  [{'OK' if len(t) == df.shape[1] else 'FALLA'}] "
          f"filas ({len(t)}) = columnas del dataset ({df.shape[1]})")


def evidencia_objetivo(df: pd.DataFrame) -> None:
    """Sustento numérico de por qué cnt es la variable objetivo y no una predictora."""
    print("\nEVIDENCIA QUE SUSTENTA LA ELECCIÓN DE cnt COMO VARIABLE OBJETIVO")
    identidad = (df["cnt"] == df["casual"] + df["registered"]).sum()
    print(f"  cnt = casual + registered se cumple en {identidad:,} de {len(df):,} filas")
    print("  -> casual y registered determinan cnt por completo; usarlas como predictoras")
    print("     sería circular, no explicativo")
    print(f"  rango de cnt: {df['cnt'].min():,} a {df['cnt'].max():,} préstamos por hora")
    print(f"  media: {df['cnt'].mean():.2f} · mediana: {df['cnt'].median():.0f} "
          f"· desviación: {df['cnt'].std():.2f}")
    print(f"  filas con cnt == 0: {(df['cnt'] == 0).sum()} "
          "(consecuencia de la convención documentada en tarea-04)")


def main() -> None:
    df = cargar_horario()
    t = tabla(df)
    print("(a) y (b) CLASIFICACIÓN DOBLE")
    print(t[["variable", "dtype_pandas", "naturaleza", "subtipo", "rol"]].to_string(index=False))
    resumen(t)
    evidencia_objetivo(df)
    verificar_cierre(t, df)


if __name__ == "__main__":
    main()
