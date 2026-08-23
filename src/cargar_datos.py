"""Carga de los archivos originales del Bike Sharing Dataset.

Actividad evaluativa 1 - Ciencia de Datos II, Unidad 1.
Jairo Alonso Osorio Cruz - Universidad de Cartagena.

Este modulo es la unica puerta de entrada a los datos. Abre los archivos de
data/raw/ en modo lectura y no los modifica en ningun caso: la actividad
describe y diagnostica, no transforma. Por eso aqui no hay imputacion de nulos,
ni eliminacion de duplicados, ni conversion de tipos mas alla de lo necesario
para inspeccionar la variable de fecha.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
DIR_CRUDO = RAIZ / "data" / "raw"

ARCHIVO_HORARIO = DIR_CRUDO / "hour.csv"
ARCHIVO_DIARIO = DIR_CRUDO / "day.csv"
ARCHIVO_README = DIR_CRUDO / "Readme.txt"

# Hashes registrados al descargar el conjunto (22/08/2026).
# Sirven para comprobar que el dato original sigue intacto.
HASHES_ESPERADOS = {
    "hour.csv": "e03de4ee4ef4dc376ac6e04bf829673c6269e8eba5c60fa121640fa2f829504f",
    "day.csv": "a6bcf826782d3c0fbfdcbeead17cd0884185a0dafe8ff10cd48a874ee7ba18be",
    "Readme.txt": "b92c8628622948bf0828c43a1b315d1517c3d7fd63654730d0dea379b8e88175",
}


def sha256(ruta: Path) -> str:
    """Devuelve el SHA-256 del archivo indicado."""
    h = hashlib.sha256()
    with ruta.open("rb") as f:
        for bloque in iter(lambda: f.read(65536), b""):
            h.update(bloque)
    return h.hexdigest()


def verificar_integridad() -> dict[str, bool]:
    return {
        nombre: sha256(DIR_CRUDO / nombre) == esperado
        for nombre, esperado in HASHES_ESPERADOS.items()
    }


def cargar_horario() -> pd.DataFrame:
    """Carga hour.csv tal como viene en la fuente, sin transformar."""
    return pd.read_csv(ARCHIVO_HORARIO)


def cargar_diario() -> pd.DataFrame:
    """Carga day.csv tal como viene en la fuente, sin transformar."""
    return pd.read_csv(ARCHIVO_DIARIO)


def fechas(df: pd.DataFrame) -> pd.Series:
    """Interpreta dteday como fecha.

    La conversion se hace sobre una copia y solo para poder describir el periodo
    cubierto; el DataFrame original conserva la columna como texto, que es como
    la entrega la fuente.
    """
    return pd.to_datetime(df["dteday"])


if __name__ == "__main__":
    for nombre, ok in verificar_integridad().items():
        print(f"{nombre:12s} integridad: {'OK' if ok else 'ALTERADO'}")
    print(f"hour.csv -> {cargar_horario().shape}")
    print(f"day.csv  -> {cargar_diario().shape}")
