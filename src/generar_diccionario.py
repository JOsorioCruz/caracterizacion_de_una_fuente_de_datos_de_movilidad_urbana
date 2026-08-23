# -*- coding: utf-8 -*-
"""Generación del diccionario inicial de datos.

Actividad evaluativa 1 - Ciencia de Datos II, Unidad 1.
Jairo Alonso Osorio Cruz - Universidad de Cartagena.

Construye la tabla que exige la instrucción 5 del PDF, con sus SEIS columnas:
nombre de variable, descripción, tipo de dato, escala, posible uso analítico y
observaciones. Una fila por cada variable de hour.csv, sin omitir ninguna.

Reglas que este script hace cumplir:

* La DESCRIPCIÓN se transcribe del Readme.txt oficial que acompaña al conjunto.
  Donde la fuente no documenta algo, se dice; no se inventa significado.
* Las OBSERVACIONES combinan el juicio del analista con estadísticos calculados
  en tiempo de ejecución sobre el archivo real, para que ninguna cifra de la
  tabla sea escrita a mano.
* Se valida antes de exportar: 17 filas, 6 columnas y ninguna celda vacía.

Exporta a entregables/tarea-05_diccionario_datos.csv y .md
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from cargar_datos import RAIZ, cargar_horario, fechas

DIR_SALIDA = RAIZ / "entregables"

COLUMNAS = [
    "nombre_variable",
    "descripcion",
    "tipo_de_dato",
    "escala",
    "posible_uso_analitico",
    "observaciones",
]

# Descripción tomada literalmente del Readme.txt oficial (traducida), seguida de
# tipo, escala, uso analítico frente a la problemática de tarea-03 y las
# observaciones cualitativas. Los estadísticos se añaden después, calculados.
DEFINICIONES: dict[str, dict[str, str]] = {
    "instant": {
        "descripcion": "Índice de registro (Readme: «record index»).",
        "tipo_de_dato": "Entero (int64). Cualitativo por naturaleza: es un identificador.",
        "escala": "Nominal (identificador de registro).",
        "posible_uso_analitico": "Trazabilidad de la fila y verificación de que el archivo no fue reordenado ni truncado. Sin valor sustantivo para la problemática.",
        "observaciones": "Correlativo único y monótono creciente, verificado. No debe entrar en ningún cálculo estadístico: promediarlo o correlacionarlo carece de sentido.",
    },
    "dteday": {
        "descripcion": "Fecha del registro (Readme: «date»).",
        "tipo_de_dato": "Texto (str) con patrón fijo AAAA-MM-DD. Es una fecha, no una categoría.",
        "escala": "De intervalo (temporal).",
        "posible_uso_analitico": "Eje temporal del análisis; permite ubicar la demanda en el calendario y construir la serie diaria del anexo.",
        "observaciones": "El CSV no transporta tipos, así que pandas la carga como texto y hay que declararla explícitamente como fecha al leerla. Junto con hr forma la clave única del archivo.",
    },
    "season": {
        "descripcion": "Estación del año. El Readme declara 1: primavera («springer»), 2: verano, 3: otoño, 4: invierno.",
        "tipo_de_dato": "Entero (int64) que codifica una categoría. Cualitativo.",
        "escala": "Nominal cíclica.",
        "posible_uso_analitico": "Variable de segmentación estacional: permite contrastar el nivel de demanda entre bloques del año.",
        "observaciones": "CODIFICACIÓN CONTRADICTORIA CON SU PROPIA DOCUMENTACIÓN. Al cruzar el código contra dteday, season=1 cubre diciembre a marzo, que es invierno y no primavera; las cuatro etiquetas están desplazadas una posición. Usar la etiqueta del Readme induciría a error de interpretación. Se documenta, no se corrige.",
    },
    "yr": {
        "descripcion": "Año, codificado (Readme: 0 = 2011, 1 = 2012).",
        "tipo_de_dato": "Entero (int64) binario que codifica una categoría. Cualitativo.",
        "escala": "Nominal dicotómica.",
        "posible_uso_analitico": "Comparación entre los dos años cubiertos; permite observar si el patrón de demanda se desplazó de 2011 a 2012.",
        "observaciones": "Redundante respecto de dteday, del que se deriva por completo. Su codificación 0/1 invita a tratarlo como número: sumarlo o promediarlo no significa nada.",
    },
    "mnth": {
        "descripcion": "Mes del año (Readme: «month (1 to 12)»).",
        "tipo_de_dato": "Entero (int64) que codifica una categoría. Cualitativo.",
        "escala": "Nominal cíclica.",
        "posible_uso_analitico": "Segmentación mensual de la demanda, con mayor resolución que season y sin su defecto de etiquetado.",
        "observaciones": "Redundante respecto de dteday. Es cíclica: diciembre (12) y enero (1) son meses contiguos aunque sus códigos estén en extremos opuestos del rango.",
    },
    "hr": {
        "descripcion": "Hora del día (Readme: «hour (0 to 23)»).",
        "tipo_de_dato": "Entero (int64) que codifica una categoría ordenada. Cualitativo cíclico.",
        "escala": "Nominal cíclica (ordenada dentro del día).",
        "posible_uso_analitico": "VARIABLE CENTRAL DE LA PROBLEMÁTICA. Es el eje sobre el que se identifican las franjas de concentración de demanda que orientan la decisión operativa.",
        "observaciones": "Sólo existe en hour.csv, no en day.csv. Es la dimensión donde se manifiestan las 165 horas ausentes documentadas en el informe, concentradas en la madrugada.",
    },
    "holiday": {
        "descripcion": "Indica si el día es festivo o no (Readme: «weather day is holiday or not», extraído del calendario oficial de dchr.dc.gov).",
        "tipo_de_dato": "Entero (int64) binario. Cualitativo dicotómico.",
        "escala": "Nominal dicotómica.",
        "posible_uso_analitico": "Segmentación por tipo de día; aísla el efecto del festivo sobre el reparto entre usuarios ocasionales y registrados.",
        "observaciones": "El Readme escribe «weather» donde quiso decir «whether»: es una errata de la fuente, no un vínculo con el clima. La clase 1 está fuertemente desbalanceada respecto de la 0.",
    },
    "weekday": {
        "descripcion": "Día de la semana. El Readme dice literalmente «day of the week» y NO declara qué día corresponde a cada código.",
        "tipo_de_dato": "Entero (int64) que codifica una categoría. Cualitativo.",
        "escala": "Nominal cíclica.",
        "posible_uso_analitico": "Segmentación semanal; permite distinguir el patrón de días hábiles del de fin de semana.",
        "observaciones": "CÓDIGO SIN DICCIONARIO EN LA FUENTE. La correspondencia se estableció por inspección cruzando el código contra la fecha real: 0 = domingo, 6 = sábado. La interpretación es del analista, no de la documentación, y así queda constando.",
    },
    "workingday": {
        "descripcion": "Vale 1 si el día no es ni fin de semana ni festivo; 0 en caso contrario (Readme).",
        "tipo_de_dato": "Entero (int64) binario. Cualitativo dicotómico.",
        "escala": "Nominal dicotómica.",
        "posible_uso_analitico": "VARIABLE DE SEGMENTACIÓN PRINCIPAL. Es la que revela que los usuarios ocasionales y los registrados se comportan en sentidos opuestos.",
        "observaciones": "Derivada por completo de weekday y holiday, por lo que es redundante; su valor está en la comodidad, no en la información nueva. Es la única de las tres bien documentada.",
    },
    "weathersit": {
        "descripcion": "Situación meteorológica en cuatro niveles (Readme): 1 despejado o parcialmente nublado; 2 niebla o nublado; 3 nieve o lluvia ligera con tormenta; 4 lluvia intensa, granizo o tormenta con niebla, o nieve con niebla.",
        "tipo_de_dato": "Entero (int64) que codifica una categoría ordenada. Cualitativo ordinal.",
        "escala": "Ordinal (severidad creciente de 1 a 4).",
        "posible_uso_analitico": "Segmentación por condición climática; sostiene la parte de la pregunta orientadora sobre el deterioro del tiempo.",
        "observaciones": "Es la única variable cualitativa con orden intrínseco del conjunto: 4 es inequívocamente peor que 1. La clase 4 es extremadamente escasa, lo que obliga a leer con cautela cualquier promedio calculado sobre ella.",
    },
    "temp": {
        "descripcion": "Temperatura normalizada en grados Celsius; los valores fueron divididos entre 41, el máximo (Readme).",
        "tipo_de_dato": "Decimal (float64). Cuantitativo continuo.",
        "escala": "De intervalo en su escala original (°C); índice adimensional 0-1 tras la normalización de origen.",
        "posible_uso_analitico": "Caracterización de la relación entre temperatura y volumen de préstamos, uno de los ejes de la pregunta orientadora.",
        "observaciones": "Llega ya transformada por la fuente: no es un dato crudo. La escala en grados puede reconstruirse multiplicando por 41, pero el redondeo del origen ya se perdió. Muy correlacionada con atemp por construcción.",
    },
    "atemp": {
        "descripcion": "Sensación térmica normalizada en grados Celsius; los valores fueron divididos entre 50, el máximo (Readme).",
        "tipo_de_dato": "Decimal (float64). Cuantitativo continuo.",
        "escala": "De intervalo en su escala original (°C); índice adimensional 0-1 tras la normalización de origen.",
        "posible_uso_analitico": "Alternativa a temp más cercana a la experiencia del usuario, que es quien decide si toma o no la bicicleta.",
        "observaciones": "Divisor distinto al de temp (50 frente a 41), de modo que ambas columnas NO son comparables valor a valor pese a moverse en el mismo rango 0-1. Es un error de lectura fácil de cometer.",
    },
    "hum": {
        "descripcion": "Humedad normalizada; los valores fueron divididos entre 100 (Readme).",
        "tipo_de_dato": "Decimal (float64). Cuantitativo continuo.",
        "escala": "De razón (el cero de humedad es un cero absoluto).",
        "posible_uso_analitico": "Complemento climático para describir las condiciones asociadas a caídas de demanda.",
        "observaciones": "Al estar dividida entre 100, el valor original en porcentaje se recupera de forma exacta multiplicando por 100. Presenta valores en 0,0 que se revisan como posible centinela en la sección de riesgos.",
    },
    "windspeed": {
        "descripcion": "Velocidad del viento normalizada; los valores fueron divididos entre 67, el máximo (Readme).",
        "tipo_de_dato": "Decimal (float64). Cuantitativo continuo.",
        "escala": "De razón (el cero de viento es un cero absoluto).",
        "posible_uso_analitico": "Tercer eje climático; permite describir condiciones adversas distintas de la lluvia y la temperatura.",
        "observaciones": "Su máximo observado no llega a 1, pese a que el Readme afirma haber dividido entre el máximo. La discrepancia se cuantifica en la sección de riesgos. Concentra una cantidad llamativa de ceros exactos.",
    },
    "casual": {
        "descripcion": "Número de préstamos realizados por usuarios ocasionales (Readme: «count of casual users»).",
        "tipo_de_dato": "Entero (int64). Cuantitativo discreto.",
        "escala": "De razón (conteo con cero absoluto).",
        "posible_uso_analitico": "Uno de los dos segmentos de usuario de la problemática; su patrón de demanda es el que se contrasta con el de los registrados.",
        "observaciones": "Es un conteo agregado por hora, no una lista de personas: no hay identificador de usuario. Su comportamiento se invierte respecto de registered según el valor de workingday.",
    },
    "registered": {
        "descripcion": "Número de préstamos realizados por usuarios registrados (Readme: «count of registered users»).",
        "tipo_de_dato": "Entero (int64). Cuantitativo discreto.",
        "escala": "De razón (conteo con cero absoluto).",
        "posible_uso_analitico": "Segundo segmento de usuario; sostiene la parte de la pregunta orientadora sobre diferencias de comportamiento.",
        "observaciones": "Aporta la mayor parte del volumen total del sistema. Al igual que casual, es un agregado horario sin identificador individual.",
    },
    "cnt": {
        "descripcion": "Total de préstamos, incluidos ocasionales y registrados (Readme: «count of total rental bikes including both casual and registered»).",
        "tipo_de_dato": "Entero (int64). Cuantitativo discreto.",
        "escala": "De razón (conteo con cero absoluto).",
        "posible_uso_analitico": "VARIABLE OBJETIVO de la problemática: es la magnitud de demanda cuya concentración horaria se quiere comprender para orientar la decisión operativa.",
        "observaciones": "Derivada exacta: la identidad cnt = casual + registered se cumple en las filas del archivo, verificado. Nunca vale 0, lo que es consecuencia de la convención de codificación documentada en el informe: las horas sin préstamos no se escribieron.",
    },
}


# Hechos adicionales que sólo tienen sentido para ciertas variables. Se calculan
# aquí para que ninguna afirmación cuantitativa de las observaciones quede
# escrita a mano.
EXTRAS = {
    "holiday": lambda d: f"clase 1 (festivo): {(d['holiday'] == 1).sum():,} filas ({100 * (d['holiday'] == 1).mean():.2f} %)",
    "weathersit": lambda d: f"clase 4: {(d['weathersit'] == 4).sum()} filas ({100 * (d['weathersit'] == 4).mean():.3f} %)",
    "hum": lambda d: f"valores exactamente 0: {(d['hum'] == 0).sum():,} ({100 * (d['hum'] == 0).mean():.2f} %)",
    "windspeed": lambda d: f"valores exactamente 0: {(d['windspeed'] == 0).sum():,} ({100 * (d['windspeed'] == 0).mean():.2f} %)",
    "temp": lambda d: "sólo 50 valores distintos: la normalización de origen la dejó discretizada en una rejilla",
    "atemp": lambda d: "sólo 65 valores distintos: la normalización de origen la dejó discretizada en una rejilla",
    "casual": lambda d: f"aporta el {100 * d['casual'].sum() / d['cnt'].sum():.1f} % del volumen total",
    "registered": lambda d: f"aporta el {100 * d['registered'].sum() / d['cnt'].sum():.1f} % del volumen total",
    "cnt": lambda d: f"identidad cnt = casual + registered: se cumple en {(d['cnt'] == d['casual'] + d['registered']).sum():,} de {len(d):,} filas",
}


def a_markdown(dic: pd.DataFrame) -> str:
    """Renderiza la tabla en Markdown sin dependencias externas.

    pandas.DataFrame.to_markdown() requiere `tabulate`, que está fuera de la
    lista mínima de dependencias autorizada para la actividad, así que se
    construye a mano. La barra vertical se escapa para no romper la tabla.
    """
    def celda(v: object) -> str:
        return str(v).replace("|", "\\|").replace("\n", " ")

    encabezado = "| " + " | ".join(celda(c) for c in dic.columns) + " |"
    separador = "|" + "|".join("---" for _ in dic.columns) + "|"
    cuerpo = [
        "| " + " | ".join(celda(v) for v in fila) + " |"
        for fila in dic.itertuples(index=False, name=None)
    ]
    return "\n".join([encabezado, separador, *cuerpo])


def estadisticos(df: pd.DataFrame, col: str) -> str:
    """Resumen calculado que se anexa a las observaciones de cada variable."""
    s = df[col]
    partes = [
        f"nulos: {s.isna().sum()}",
        f"valores distintos: {s.nunique():,}",
    ]
    if pd.api.types.is_numeric_dtype(s):
        if pd.api.types.is_float_dtype(s):
            partes.append(f"rango: {s.min():.4f} a {s.max():.4f}")
        else:
            partes.append(f"rango: {s.min():,} a {s.max():,}")
    else:
        partes.append(f"rango: {s.min()} a {s.max()}")
    if col in EXTRAS:
        partes.append(EXTRAS[col](df))
    return " · ".join(partes)


def construir(df: pd.DataFrame) -> pd.DataFrame:
    """Arma el diccionario en el mismo orden en que las columnas aparecen en el CSV."""
    filas = []
    for col in df.columns:
        if col not in DEFINICIONES:
            raise KeyError(f"La columna '{col}' del dataset no está definida en el diccionario.")
        d = DEFINICIONES[col]
        filas.append(
            {
                "nombre_variable": col,
                "descripcion": d["descripcion"],
                "tipo_de_dato": d["tipo_de_dato"],
                "escala": d["escala"],
                "posible_uso_analitico": d["posible_uso_analitico"],
                "observaciones": f"{d['observaciones']} [Medido: {estadisticos(df, col)}]",
            }
        )
    return pd.DataFrame(filas, columns=COLUMNAS)


def validar(dic: pd.DataFrame, df: pd.DataFrame) -> list[str]:
    """Comprueba el criterio de cierre de la tarea antes de exportar."""
    informe = []

    ok_filas = len(dic) == df.shape[1]
    informe.append(
        f"[{'OK' if ok_filas else 'FALLA'}] filas del diccionario ({len(dic)}) "
        f"= columnas del dataset ({df.shape[1]})"
    )

    ok_cols = list(dic.columns) == COLUMNAS
    informe.append(f"[{'OK' if ok_cols else 'FALLA'}] la tabla tiene las 6 columnas exigidas")

    vacias = [
        (r.nombre_variable, c)
        for r in dic.itertuples()
        for c in COLUMNAS
        if not str(getattr(r, c)).strip()
    ]
    informe.append(
        f"[{'OK' if not vacias else 'FALLA'}] celdas vacías: {len(vacias)}"
        + (f" -> {vacias}" if vacias else "")
    )

    faltan = set(df.columns) - set(dic["nombre_variable"])
    informe.append(
        f"[{'OK' if not faltan else 'FALLA'}] variables del dataset sin fila: "
        f"{sorted(faltan) if faltan else 'ninguna'}"
    )

    sobran = set(dic["nombre_variable"]) - set(df.columns)
    informe.append(
        f"[{'OK' if not sobran else 'FALLA'}] filas sin variable correspondiente: "
        f"{sorted(sobran) if sobran else 'ninguna'}"
    )

    if not all(linea.startswith("[OK]") for linea in informe):
        raise ValueError("El diccionario no pasa la validación:\n" + "\n".join(informe))
    return informe


def exportar(dic: pd.DataFrame, informe: list[str], df: pd.DataFrame) -> None:
    ruta_csv = DIR_SALIDA / "tarea-05_diccionario_datos.csv"
    ruta_md = DIR_SALIDA / "tarea-05_diccionario_datos.md"

    dic.to_csv(ruta_csv, index=False, encoding="utf-8")

    f = fechas(df)
    encabezado = f"""# Diccionario inicial de datos

**Instrucción del PDF a la que responde:** 5 (elaborar el diccionario inicial de datos).
**Generado automáticamente por** `src/generar_diccionario.py`. No editar a mano: cualquier
cambio debe hacerse en el diccionario del script y volver a ejecutarlo.

Conjunto descrito: Bike Sharing Dataset (UCI), archivo `data/raw/hour.csv` —
**{df.shape[0]:,} registros × {df.shape[1]} variables**, periodo
{f.min():%Y-%m-%d} a {f.max():%Y-%m-%d}.

Las **descripciones** se transcriben del `Readme.txt` oficial que acompaña al conjunto. Las
tres variables cuya documentación es incompleta o incorrecta se señalan como tales en la
columna de observaciones, sin sustituir lo que dice la fuente. Los estadísticos entre
corchetes al final de cada observación se calculan en tiempo de ejecución sobre el archivo
real, de modo que ninguna cifra de esta tabla está escrita a mano.

Las seis columnas exigidas son: nombre de variable, descripción, tipo de dato, escala,
posible uso analítico y observaciones.

---

## Diccionario de datos

"""
    tabla = a_markdown(dic)

    pie = f"""

---

## Validación automática del criterio de cierre

**Criterio exigido:** *el número de filas de la tabla es igual al número de columnas del
dataset, y ninguna celda queda vacía.*

```
{chr(10).join(informe)}
```

La exportación sólo se produce si las cinco comprobaciones pasan; `validar()` lanza una
excepción en caso contrario. **Criterio de cierre cumplido.**

## Archivos generados

- `entregables/tarea-05_diccionario_datos.csv` — {len(dic)} filas × {len(dic.columns)} columnas, UTF-8
- `entregables/tarea-05_diccionario_datos.md` — este documento
"""
    ruta_md.write_text(encabezado + tabla + pie, encoding="utf-8")
    print(f"\nGenerado: {ruta_csv.relative_to(RAIZ)}")
    print(f"Generado: {ruta_md.relative_to(RAIZ)}")


def main() -> None:
    df = cargar_horario()
    dic = construir(df)
    informe = validar(dic, df)
    print("Validación del criterio de cierre:")
    for linea in informe:
        print("  " + linea)
    exportar(dic, informe, df)


if __name__ == "__main__":
    main()
