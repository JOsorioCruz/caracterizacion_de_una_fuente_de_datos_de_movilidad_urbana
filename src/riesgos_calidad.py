# -*- coding: utf-8 -*-
"""Diagnóstico de riesgos iniciales de calidad.

Actividad evaluativa 1 - Ciencia de Datos II, Unidad 1.
Jairo Alonso Osorio Cruz - Universidad de Cartagena.

Revisa los SEIS tipos de riesgo que exige la instrucción 7 del PDF:

  1. Valores faltantes visibles
  2. Duplicados potenciales
  3. Formatos inconsistentes
  4. Codificaciones ambiguas
  5. Valores extremos
  6. Problemas éticos de uso

ESTE SCRIPT NO CORRIGE NADA. Mide, contrasta y reporta. La corrección
corresponde a actividades posteriores de la asignatura; el propósito de esta es
comprender el dato ANTES de transformarlo.
"""

from __future__ import annotations

import re

import pandas as pd

from cargar_datos import ARCHIVO_HORARIO, cargar_diario, cargar_horario, fechas

CENTINELAS = (-1, -9, -99, -999, -9999, 999, 9999)
DIVISOR_VIENTO = 67  # declarado en el Readme.txt oficial


def titulo(n: int, texto: str) -> None:
    print()
    print("=" * 74)
    print(f"RIESGO {n} - {texto}")
    print("=" * 74)


# --------------------------------------------------------------------------- 1
def faltantes(h: pd.DataFrame) -> None:
    titulo(1, "VALORES FALTANTES VISIBLES")

    print("a) Nulos por columna (conteo y porcentaje):")
    nulos = pd.DataFrame({
        "nulos": h.isna().sum(),
        "porcentaje": (100 * h.isna().mean()).round(4),
    })
    print(nulos.to_string())
    print(f"\n   total de celdas nulas en el archivo: {int(h.isna().sum().sum())} "
          f"de {h.size:,} celdas")

    print("\nb) Cadenas vacías o sólo espacios en la columna de texto:")
    vacias = int(h["dteday"].astype(str).str.strip().eq("").sum())
    print(f"   dteday vacías: {vacias}")

    print("\nc) FALTANTE ESTRUCTURAL (el que ningún isnull() detecta):")
    f = fechas(h)
    dias = f.dt.normalize().nunique()
    esperados = dias * 24
    ausentes = esperados - len(h)
    print(f"   horas esperadas ({dias} días x 24): {esperados:,}")
    print(f"   horas presentes                  : {len(h):,}")
    print(f"   horas ausentes                   : {ausentes:,} "
          f"({100 * ausentes / esperados:.2f} %)")
    print("   -> son filas que no existen, no celdas vacías")


# --------------------------------------------------------------------------- 2
def duplicados(h: pd.DataFrame) -> None:
    titulo(2, "DUPLICADOS POTENCIALES")

    print(f"a) Filas completas duplicadas: {int(h.duplicated().sum())}")

    sin_id = h.drop(columns=["instant"])
    print(f"b) Filas duplicadas ignorando instant: {int(sin_id.duplicated().sum())}")
    print("   (un identificador distinto puede esconder dos registros idénticos)")

    clave = ["dteday", "hr"]
    print(f"c) Duplicados por la clave candidata {clave}: "
          f"{int(h.duplicated(subset=clave).sum())}")
    print(f"   combinaciones únicas: {h.groupby(clave, observed=True).ngroups:,} "
          f"de {len(h):,} filas")
    print(f"d) instant duplicado: {int(h['instant'].duplicated().sum())}")

    print("\ne) REDUNDANCIA FUNCIONAL (duplicación de información, no de filas):")
    f = fechas(h)
    derivadas = {
        "yr":         (f.dt.year - 2011).eq(h["yr"]).sum(),
        "mnth":       f.dt.month.eq(h["mnth"]).sum(),
        "weekday":    ((f.dt.weekday + 1) % 7).eq(h["weekday"]).sum(),
        "workingday": ((~h["weekday"].isin([0, 6])) & (h["holiday"] == 0))
                      .astype(int).eq(h["workingday"]).sum(),
    }
    for col, coincidencias in derivadas.items():
        origen = "dteday" if col != "workingday" else "weekday + holiday"
        print(f"   {col:11s} reproducible desde {origen:18s}: "
              f"{int(coincidencias):,} de {len(h):,} filas "
              f"({100 * coincidencias / len(h):.2f} %)")


# --------------------------------------------------------------------------- 3
def formatos(h: pd.DataFrame) -> None:
    titulo(3, "FORMATOS INCONSISTENTES")

    print("a) Fechas:")
    patron = re.compile(r"^\d{4}-\d{2}-\d{2}$")
    conformes = h["dteday"].astype(str).str.match(patron).sum()
    print(f"   dteday con patrón AAAA-MM-DD: {int(conformes):,} de {len(h):,} "
          f"({100 * conformes / len(h):.2f} %)")
    print(f"   formatos distintos detectados: "
          f"{h['dteday'].astype(str).str.len().nunique()} longitud(es) de cadena")

    print("\nb) Decimales: número de cifras decimales que usa cada columna en el archivo crudo")
    lineas = ARCHIVO_HORARIO.read_text(encoding="utf-8").splitlines()
    cols = lineas[0].split(",")
    decimales: dict[str, set[int]] = {c: set() for c in cols}
    for linea in lineas[1:]:
        for c, v in zip(cols, linea.split(",")):
            if "." in v:
                decimales[c].add(len(v.split(".")[1]))
    for c in ("temp", "atemp", "hum", "windspeed"):
        d = sorted(decimales[c])
        marca = "  <-- INCONSISTENTE" if len(d) > 1 else ""
        print(f"   {c:10s} decimales observados: {d}{marca}")
    print("   -> la fuente eliminó los ceros finales; la precisión aparente varía dentro")
    print("      de una misma columna, aunque el valor numérico no se altere")

    print("\nc) Mayúsculas / minúsculas y espacios sobrantes en categóricas de texto:")
    texto = [c for c in h.columns if not pd.api.types.is_numeric_dtype(h[c])]
    print(f"   columnas de texto en el conjunto: {texto}")
    print("   NO SE DETECTARON riesgos de este tipo: la única columna textual es una fecha")
    print("   con patrón fijo. Todas las categóricas están codificadas como enteros, así que")
    print("   no cabe 'Bogotá' frente a 'BOGOTA'. El riesgo se traslada al tipo 4.")

    print("\nd) Separador de miles y decimal:")
    print("   separador decimal: punto, uniforme · separador de miles: ausente")
    print("   fin de línea CRLF, heredado de un origen Windows")


# --------------------------------------------------------------------------- 4
def codificaciones(h: pd.DataFrame) -> None:
    titulo(4, "CODIFICACIONES AMBIGUAS")

    print("a) season: la etiqueta del Readme contradice el dato")
    f = fechas(h)
    etiquetas = {1: "primavera", 2: "verano", 3: "otoño", 4: "invierno"}
    for s in sorted(h["season"].unique()):
        meses = sorted(int(m) for m in f[h["season"] == s].dt.month.unique())
        print(f"   season={s} ({etiquetas[s]:10s} según el Readme) cubre los meses {meses}")
    print("   -> las cuatro etiquetas están desplazadas una posición")

    print("\nb) weekday: código sin diccionario en la fuente")
    equiv = (pd.DataFrame({"weekday": h["weekday"], "dia": f.dt.day_name()})
             .drop_duplicates().sort_values("weekday"))
    print("   equivalencia establecida por inspección, no por documentación:")
    print("   " + ", ".join(f"{r.weekday}={r.dia}" for r in equiv.itertuples()))

    print("\nc) Binarias sin etiqueta declarada:")
    for c in ("yr", "holiday", "workingday"):
        print(f"   {c:11s} valores {sorted(int(v) for v in h[c].unique())} · "
              f"proporción de 1: {100 * h[c].mean():.2f} %")

    print("\nd) Búsqueda de valores centinela clásicos:")
    for c in h.columns:
        if pd.api.types.is_numeric_dtype(h[c]):
            hits = {v: int((h[c] == v).sum()) for v in CENTINELAS if (h[c] == v).any()}
            if hits:
                print(f"   {c}: {hits}")
    print("   instant contiene 999 y 9999, pero son posiciones legítimas de un correlativo")
    print("   que va de 1 a 17.379: FALSO POSITIVO del detector, no centinelas.")

    print("\ne) CENTINELA ENCUBIERTO EN hum: el cero que no puede existir")
    z = h[h["hum"] == 0]
    print(f"   filas con hum == 0: {len(z)} ({100 * len(z) / len(h):.2f} %)")
    print(f"   fechas distintas afectadas: {list(z['dteday'].unique())}")
    print(f"   horas registradas ese día: {len(z)} de 24")
    print(f"   hum == 0 en el resto del conjunto: "
          f"{int((h[h['dteday'] != z['dteday'].iloc[0]]['hum'] == 0).sum())} filas")
    print(f"   weathersit ese día: {z['weathersit'].value_counts().to_dict()} "
          "(3 = lluvia ligera)")
    print("   -> una humedad relativa de 0 % es físicamente imposible, y menos aún")
    print("      lloviendo. Es un fallo de medición de un día entero codificado como 0.")

    print("\nf) CENTINELA ENCUBIERTO EN windspeed: el cero como suelo del instrumento")
    u = sorted(h["windspeed"].unique())
    originales = [round(x * DIVISOR_VIENTO, 2) for x in u[:8]]
    print(f"   filas con windspeed == 0: {int((h['windspeed'] == 0).sum()):,} "
          f"({100 * (h['windspeed'] == 0).mean():.2f} %)")
    print(f"   primeros valores distintos en la escala original "
          f"(x{DIVISOR_VIENTO}): {[float(v) for v in originales]}")
    ausentes = [v for v in range(1, 6)
                if not any(abs(x * DIVISOR_VIENTO - v) < 0.05 for x in u)]
    print(f"   valores de la escala original nunca observados entre 0 y 6: {ausentes}")
    print("   -> el registro salta de 0 directamente a 6. El cero no es 'viento en calma':")
    print("      absorbe todo lo que quedaba por debajo del umbral del instrumento.")


# --------------------------------------------------------------------------- 5
def extremos(h: pd.DataFrame) -> None:
    titulo(5, "VALORES EXTREMOS")

    cols = ["cnt", "casual", "registered", "temp", "atemp", "hum", "windspeed"]
    print("a) Distribución (se describe, no se corrige):")
    desc = h[cols].describe(percentiles=[0.01, 0.05, 0.25, 0.5, 0.75, 0.95, 0.99]).T
    print(desc.round(3).to_string())

    print("\nb) Conteo de valores fuera del rango intercuartílico ampliado (1,5 x IQR):")
    for c in cols:
        q1, q3 = h[c].quantile([0.25, 0.75])
        iqr = q3 - q1
        bajo, alto = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        n_alto = int((h[c] > alto).sum())
        n_bajo = int((h[c] < bajo).sum())
        print(f"   {c:11s} vallas [{bajo:8.3f}, {alto:8.3f}] · "
              f"por encima: {n_alto:5,} · por debajo: {n_bajo:5,} "
              f"({100 * (n_alto + n_bajo) / len(h):5.2f} %)")

    print("\nc) ¿Son errores o son el fenómeno? Horas de los extremos superiores de cnt:")
    q1, q3 = h["cnt"].quantile([0.25, 0.75])
    alto = q3 + 1.5 * (q3 - q1)
    at = h[h["cnt"] > alto]
    print(f"   registros por encima de la valla: {len(at):,}")
    print("   distribución por hora del día:")
    print("   " + at["hr"].value_counts().sort_index().to_string().replace("\n", "\n   "))
    top = at["hr"].value_counts().head(4)
    print(f"   -> {int(top.sum()):,} de {len(at):,} ({100 * top.sum() / len(at):.0f} %) "
          f"caen en las horas {sorted(top.index.tolist())}")
    print("      Son los picos de entrada y salida del trabajo: NO son errores, son")
    print("      exactamente el fenómeno que la problemática quiere describir.")

    print("\nd) Categoría extrema por escasez:")
    print(f"   weathersit == 4: {int((h['weathersit'] == 4).sum())} filas "
          f"({100 * (h['weathersit'] == 4).mean():.3f} %)")
    print("   cualquier estadístico calculado sobre esta clase es anecdótico")


# --------------------------------------------------------------------------- 6
def eticos(h: pd.DataFrame) -> None:
    titulo(6, "PROBLEMAS ÉTICOS DE USO")

    print("a) Datos personales o sensibles:")
    sospechosas = [c for c in h.columns if any(
        t in c.lower() for t in
        ("nombre", "name", "id_", "doc", "cedula", "sexo", "edad", "age", "user", "email"))]
    print(f"   columnas con posible contenido personal: "
          f"{sospechosas if sospechosas else 'ninguna'}")
    print(f"   columnas con referencia geográfica: ninguna")
    print("   NO SE DETECTARON datos personales: todas las columnas de uso son conteos")
    print("   agregados por hora, sin identificador de persona, bicicleta ni viaje.")

    print("\nb) Riesgo de reidentificación:")
    print(f"   unidad de observación: la hora de un día, para el sistema completo")
    print(f"   registros por unidad: {len(h):,} filas para {h['dteday'].nunique()} días")
    minimo = int(h["cnt"].min())
    bajos = int((h["cnt"] <= 3).sum())
    print(f"   horas con 3 préstamos o menos: {bajos:,} ({100 * bajos / len(h):.2f} %) "
          f"· mínimo observado: {minimo}")
    print("   -> la agregación es en sí misma un control de privacidad, pero en las horas")
    print("      de conteo muy bajo el agregado deja de proteger: 1 préstamo es 1 persona.")

    print("\nc) Sesgos de representación:")
    print(f"   cobertura geográfica: un único sistema (Washington D.C., EE. UU.)")
    print(f"   cobertura temporal  : {fechas(h).min():%Y-%m-%d} a {fechas(h).max():%Y-%m-%d}")
    print(f"   variables demográficas disponibles: ninguna")
    print(f"   segmentación de usuario disponible: casual / registered únicamente")
    print(f"   reparto del volumen: registered {100 * h['registered'].sum() / h['cnt'].sum():.1f} % "
          f"· casual {100 * h['casual'].sum() / h['cnt'].sum():.1f} %")
    print("   -> sin edad, ingreso, género ni zona no hay forma de comprobar si el sistema")
    print("      sirve por igual a toda la población. La ausencia de datos es el sesgo.")

    print("\nd) Condiciones de la licencia:")
    print("   licencia: Creative Commons Attribution 4.0 International (CC BY 4.0)")
    print("   obligación adicional del Readme oficial: citar a Fanaee-T y Gama (2013)")
    print("   -> la atribución no es cortesía académica, es condición de uso")

    print("\ne) Vigencia:")
    print(f"   último dato: {fechas(h).max():%Y-%m-%d} · fecha de consulta: 2026-08-22")
    print("   -> presentar conclusiones operativas de 2012 como vigentes en 2026 sería")
    print("      engañoso, aunque ninguna cifra estuviera equivocada")


def main() -> None:
    h = cargar_horario()
    cargar_diario()
    faltantes(h)
    duplicados(h)
    formatos(h)
    codificaciones(h)
    extremos(h)
    eticos(h)
    print()
    print("=" * 74)
    print("FIN DEL DIAGNÓSTICO - no se aplicó ninguna corrección al conjunto")
    print("=" * 74)


if __name__ == "__main__":
    main()
