"""Perfilado descriptivo de la fuente de datos.

Actividad evaluativa 1 - Ciencia de Datos II, Unidad 1.
Jairo Alonso Osorio Cruz - Universidad de Cartagena.

Produce los SIETE elementos que exige la instruccion 4 del PDF de la actividad:
tipo de archivo, numero de registros, numero de variables, formato, unidad de
observacion, periodo cubierto y limitaciones. Todas las cifras del informe salen
de aqui; ninguna se estima.

Este script solo lee y mide. No corrige nada.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from cargar_datos import (
    ARCHIVO_DIARIO,
    ARCHIVO_HORARIO,
    cargar_diario,
    cargar_horario,
    fechas,
    verificar_integridad,
)

# Divisores de normalizacion declarados en el Readme.txt oficial de la fuente.
DIVISORES = {"temp": 41, "atemp": 50, "hum": 100, "windspeed": 67}


def titulo(texto: str) -> None:
    print()
    print("=" * 74)
    print(texto)
    print("=" * 74)


def describir_archivo(ruta: Path) -> None:
    """Elemento 1 y 4: caracteristicas fisicas y de formato del archivo."""
    crudo = ruta.read_bytes()
    try:
        crudo.decode("utf-8")
        codificacion = "UTF-8 valido"
    except UnicodeDecodeError:
        codificacion = "no decodifica como UTF-8"

    salto = "CRLF (\\r\\n)" if b"\r\n" in crudo else "LF (\\n)"
    lineas = crudo.decode("utf-8", errors="replace").splitlines()
    cabecera = lineas[0]

    print(f"archivo              : {ruta.name}")
    print(f"extension            : {ruta.suffix}")
    print(f"tamano               : {ruta.stat().st_size:,} bytes")
    print(f"codificacion         : {codificacion}")
    print(f"fin de linea         : {salto}")
    print(f"lineas totales       : {len(lineas):,}  (1 de cabecera + {len(lineas) - 1:,} de datos)")
    print(f"delimitador          : coma  -> {cabecera.count(',')} comas en la cabecera")
    print(f"comillas / escapes   : {'presentes' if '\"' in cabecera else 'ausentes en la cabecera'}")
    print(f"cabecera             : {cabecera}")


def describir_estructura(df: pd.DataFrame, nombre: str) -> None:
    """Elementos 2 y 3: numero de registros y numero de variables."""
    print(f"{nombre}: {df.shape[0]:,} registros x {df.shape[1]} variables")
    print(f"memoria en RAM       : {df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
    print("\ntipos que infiere pandas al cargar:")
    conteo = df.dtypes.astype(str).value_counts()
    for tipo, n in conteo.items():
        cols = [c for c in df.columns if str(df[c].dtype) == tipo]
        print(f"  {tipo:8s} ({n:2d}): {', '.join(cols)}")


def describir_unidad(df: pd.DataFrame) -> None:
    """Elemento 5: unidad de observacion, comprobada por unicidad de la clave."""
    clave = ["dteday", "hr"]
    combinaciones = df.groupby(clave, observed=True).size()
    print(f"clave candidata      : {clave}")
    print(f"combinaciones unicas : {len(combinaciones):,} de {len(df):,} filas")
    print(f"clave unica          : {len(combinaciones) == len(df)}")
    print(f"instant es correlativo y unico: "
          f"{df['instant'].is_unique and df['instant'].is_monotonic_increasing}")
    print("-> cada fila representa UNA hora de UN dia concreto del sistema completo")


def describir_periodo(df: pd.DataFrame) -> None:
    """Elemento 6: periodo cubierto y completitud del calendario."""
    f = fechas(df)
    dias_distintos = f.dt.normalize().nunique()
    span = (f.max() - f.min()).days + 1
    esperados = dias_distintos * 24

    print(f"primera fecha        : {f.min():%Y-%m-%d}")
    print(f"ultima fecha         : {f.max():%Y-%m-%d}")
    print(f"amplitud del rango   : {span:,} dias calendario")
    print(f"dias distintos       : {dias_distintos:,}")
    print(f"dias del rango sin registro: {span - dias_distintos}")
    print(f"registros horarios esperados si la serie fuera completa: {esperados:,}")
    print(f"registros horarios presentes                          : {len(df):,}")
    print(f"registros horarios ausentes                           : {esperados - len(df):,}"
          f"  ({100 * (esperados - len(df)) / esperados:.2f} %)")


def describir_limitaciones(h: pd.DataFrame, d: pd.DataFrame) -> None:
    """Elemento 7: limitaciones medibles de la fuente."""
    print("a) Variables meteorologicas normalizadas en origen (rango observado):")
    for col, div in DIVISORES.items():
        print(f"   {col:10s} min={h[col].min():.4f}  max={h[col].max():.4f}"
              f"   -> escala original aprox. 0 a {div}")

    print("\nb) Ausencia de dimension espacial:")
    espaciales = [c for c in h.columns
                  if any(t in c.lower() for t in ("est", "lat", "lon", "zona", "station"))]
    print(f"   columnas con referencia geografica: {espaciales if espaciales else 'ninguna'}")
    print("   el conteo esta agregado para todo el sistema, no por estacion")

    print("\nc) Ausencia de registro individual de viaje:")
    print("   no hay identificador de usuario, de bicicleta ni de viaje;")
    print("   las columnas de uso son conteos agregados por hora")

    print("\nd) Coherencia entre los dos archivos del paquete:")
    suma_horaria = h.groupby("dteday")["cnt"].sum()
    total_diario = d.set_index("dteday")["cnt"]
    comparacion = pd.concat([suma_horaria, total_diario], axis=1,
                            keys=["suma_de_horas", "total_dia"])
    discrepantes = comparacion[comparacion["suma_de_horas"] != comparacion["total_dia"]]
    print(f"   dias en que la suma horaria NO coincide con day.csv: {len(discrepantes)}")
    if len(discrepantes):
        print(f"   diferencia total acumulada: {int((discrepantes['total_dia'] - discrepantes['suma_de_horas']).sum()):,} prestamos")
        print("   muestra de dias discrepantes:")
        print(discrepantes.head(5).to_string().replace("\n", "\n   "))

    print("\ne) Antiguedad de la ventana temporal:")
    print(f"   ultima fecha registrada: {fechas(h).max():%Y-%m-%d}")
    print("   frente a la fecha de consulta (2026-08-22): 13 anos de desfase")


def describir_ausencias(h: pd.DataFrame, d: pd.DataFrame) -> None:
    """Naturaleza de las 165 horas ausentes: no es dato perdido, es convencion.

    Si la serie horaria estuviera completa habria 731 x 24 = 17.544 filas y solo
    hay 17.379. La pregunta es si esas 165 horas son dato perdido o son horas de
    demanda cero que la fuente decidio no escribir. Tres comprobaciones lo
    resuelven sin necesidad de suponer nada.
    """
    f = fechas(h)
    completo = pd.MultiIndex.from_product(
        [pd.date_range(f.min(), f.max(), freq="D"), range(24)], names=["dia", "hr"]
    )
    presente = pd.MultiIndex.from_arrays([f.dt.normalize(), h["hr"]], names=["dia", "hr"])
    faltantes = completo.difference(presente).to_frame(index=False)

    print(f"1) ninguna fila registra demanda cero: min(cnt) = {h['cnt'].min()}, "
          f"filas con cnt==0: {(h['cnt'] == 0).sum()}")

    suma_horaria = h.groupby("dteday")["cnt"].sum()
    total_diario = d.set_index("dteday")["cnt"]
    coinciden = int((suma_horaria == total_diario).sum())
    print(f"2) dias en que la suma de las horas presentes iguala el total de day.csv: "
          f"{coinciden} de {len(total_diario)}")
    print("   -> las horas ausentes aportaron exactamente 0 prestamos")

    print(f"3) las ausencias se concentran en la madrugada "
          f"({len(faltantes):,} horas en {faltantes['dia'].nunique()} dias distintos):")
    por_hora = faltantes["hr"].value_counts().sort_index()
    madrugada = int(por_hora.loc[2:5].sum())
    for hora, n in por_hora.items():
        barra = "#" * n
        print(f"   hr={hora:02d}  {n:2d}  {barra}")
    print(f"   entre las 02:00 y las 05:00 se acumulan {madrugada} de {len(faltantes)} "
          f"ausencias ({100 * madrugada / len(faltantes):.0f} %)")

    total = h["cnt"].sum()
    print("\n   Consecuencia medible sobre cualquier promedio horario:")
    print(f"   media sobre las {len(h):,} filas presentes : {total / len(h):.2f} prestamos/hora")
    print(f"   media sobre las 17,544 horas reales    : {total / 17544:.2f} prestamos/hora")
    print(f"   sobreestimacion por ignorar la ausencia: "
          f"{100 * (total / len(h)) / (total / 17544) - 100:.2f} %")


def main() -> None:
    titulo("VERIFICACION DE INTEGRIDAD DE data/raw/")
    for nombre, ok in verificar_integridad().items():
        print(f"  {nombre:12s} {'OK' if ok else 'ALTERADO'}")

    h = cargar_horario()
    d = cargar_diario()

    titulo("ELEMENTOS 1 Y 4 - TIPO DE ARCHIVO Y FORMATO")
    describir_archivo(ARCHIVO_HORARIO)
    print()
    describir_archivo(ARCHIVO_DIARIO)

    titulo("ELEMENTOS 2 Y 3 - REGISTROS Y VARIABLES")
    describir_estructura(h, "hour.csv (archivo principal)")
    print()
    describir_estructura(d, "day.csv (agregacion complementaria)")

    titulo("ELEMENTO 5 - UNIDAD DE OBSERVACION")
    describir_unidad(h)

    titulo("ELEMENTO 6 - PERIODO CUBIERTO")
    describir_periodo(h)

    titulo("ELEMENTO 7 - LIMITACIONES")
    describir_limitaciones(h, d)

    titulo("ELEMENTO 7 (detalle) - NATURALEZA DE LAS HORAS AUSENTES")
    describir_ausencias(h, d)


if __name__ == "__main__":
    main()
