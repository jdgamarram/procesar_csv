"""Módulo para procesamiento y análisis de archivos CSV."""

import statistics
from pathlib import Path
from typing import Literal, Optional

import pandas as pd

DropStrategy = Literal["drop", "impute"]
"""Estrategia para manejo de valores nulos en el DataFrame."""


def detectar_delimitador(ruta: Path, num_lineas: int = 5) -> str:
    """Detecta el delimitador de un archivo CSV.

    Args:
        ruta: Ruta al archivo CSV.
        num_lineas: Número de líneas a muestrear.

    Returns:
        El delimitador detectado (',', ';' o '\\t').

    Raises:
        FileNotFoundError: Si el archivo no existe.
        pd.errors.EmptyDataError: Si el archivo está vacío.
    """
    if not ruta.exists():
        raise FileNotFoundError(f"El archivo no existe: {ruta}")

    with open(ruta, encoding="utf-8") as f:
        primeras_lineas = [f.readline() for _ in range(num_lineas)]

    contenido = "".join(primeras_lineas)
    if not contenido.strip():
        raise pd.errors.EmptyDataError("El archivo CSV está vacío")

    contadores = {",": 0, ";": 0, "\t": 0}
    for linea in primeras_lineas:
        for delim in contadores:
            contadores[delim] += linea.count(delim)

    delimitador = max(contadores, key=contadores.get)
    return delimitador


def analizar_csv(
    ruta: str | Path,
    estrategia_nulos: DropStrategy = "drop",
    valor_imputacion: Optional[float] = None,
) -> pd.DataFrame:
    """Lee y analiza un archivo CSV con estadísticas descriptivas.

    Detecta automáticamente el delimitador, calcula media, mediana,
    desviación estándar y percentiles (25, 50, 75) para columnas numéricas,
    y maneja valores nulos según la estrategia indicada.

    Args:
        ruta: Ruta al archivo CSV.
        estrategia_nulos: Estrategia para valores nulos.
            "drop": elimina filas con nulos.
            "impute": reemplaza nulos con un valor (requiere valor_imputacion).
        valor_imputacion: Valor usado para imputación cuando
            estrategia_nulos es "impute".

    Returns:
        DataFrame con las columnas numéricas y fila adicional
        con las estadísticas calculadas.

    Raises:
        FileNotFoundError: Si el archivo no existe.
        pd.errors.EmptyDataError: Si el archivo está vacío.
        ValueError: Si la estrategia es "impute" y no se proporciona
            valor_imputacion.
    """
    ruta = Path(ruta)
    delimitador = detectar_delimitador(ruta)

    df = pd.read_csv(ruta, delimiter=delimitador)

    if df.empty:
        raise pd.errors.EmptyDataError("El archivo CSV está vacío")

    if estrategia_nulos == "drop":
        df = df.dropna()
    elif estrategia_nulos == "impute":
        if valor_imputacion is None:
            raise ValueError(
                "Debe proporcionar 'valor_imputacion' cuando "
                "estrategia_nulos='impute'"
            )
        df = df.fillna(valor_imputacion)
    else:
        raise ValueError(
            f"Estrategia no válida: '{estrategia_nulos}'. "
            "Use 'drop' o 'impute'."
        )

    columnas_numericas = df.select_dtypes(include="number")

    if columnas_numericas.empty:
        return columnas_numericas

    estadisticas = {}
    for col in columnas_numericas.columns:
        valores = columnas_numericas[col].dropna()
        estadisticas[col] = {
            "media": statistics.mean(valores),
            "mediana": statistics.median(valores),
            "desv_estandar": statistics.stdev(valores),
            "percentil_25": valores.quantile(0.25),
            "percentil_50": valores.quantile(0.50),
            "percentil_75": valores.quantile(0.75),
        }

    df_est = pd.DataFrame(estadisticas).T
    df_est.index.name = "columna"
    return df_est


def main(argv: list[str] | None = None) -> None:
    """Punto de entrada desde línea de comandos.

    Parsea argumentos y delega en :func:`analizar_csv`.

    Args:
        argv: Lista de argumentos (sin el nombre del script).
            Si es ``None``, se usa ``sys.argv[1:]``.

    Uso:
        python -m src.logica.procesador <ruta_csv>
        python -m src.logica.procesador <ruta_csv> impute 0
    """
    import sys

    if argv is None:
        argv = sys.argv[1:]

    if len(argv) < 1:
        print("Uso: python procesador.py <ruta_csv> [estrategia_nulos] [valor_imputacion]")
        sys.exit(1)

    ruta = argv[0]
    estrategia = argv[1] if len(argv) > 1 else "drop"
    valor = float(argv[2]) if len(argv) > 2 else None

    resultado = analizar_csv(ruta, estrategia_nulos=estrategia, valor_imputacion=valor)
    print(resultado)


if __name__ == "__main__":  # pragma: no cover
    main()
