"""Script para procesamiento y análisis de archivos CSV.

Proporciona funciones para lectura, validación, limpieza y
cálculo de estadísticas descriptivas sobre datos tabulares.
"""

import argparse
import logging
import statistics
import sys
from pathlib import Path
from typing import Literal

import pandas as pd

logger = logging.getLogger(__name__)

DropStrategy = Literal["drop", "impute"]
Ruta = Path | str

__all__ = [
    "configurar_logger",
    "validar_archivo",
    "detectar_delimitador",
    "cargar_csv",
    "limpiar_nulos",
    "obtener_columnas_numericas",
    "calcular_estadisticas",
    "procesar_csv",
    "exportar_resultado",
    "main",
]


def configurar_logger(nivel: str = "INFO") -> None:
    """Configura el nivel de logging del módulo.

    Si el logger no tiene manejadores, agrega uno con formato
    a salida estándar.

    Args:
        nivel: Nivel de logging ('DEBUG', 'INFO', 'WARNING', 'ERROR').
    """
    nivel_upper = nivel.upper()
    logger.setLevel(getattr(logging, nivel_upper, logging.INFO))

    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(
            logging.Formatter(
                "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
            )
        )
        logger.addHandler(handler)

    logger.info("Logger configurado con nivel %s", nivel_upper)


def validar_archivo(ruta: Path) -> None:
    """Valida que un archivo exista y no esté vacío.

    Args:
        ruta: Ruta al archivo a validar.

    Raises:
        FileNotFoundError: Si el archivo no existe.
        pd.errors.EmptyDataError: Si el archivo está vacío.
    """
    if not ruta.exists():
        logger.error("Archivo no encontrado: %s", ruta)
        raise FileNotFoundError(f"El archivo no existe: {ruta}")

    if ruta.stat().st_size == 0:
        logger.error("Archivo vacío: %s", ruta)
        raise pd.errors.EmptyDataError(f"El archivo está vacío: {ruta}")

    logger.debug("Archivo validado: %s", ruta)


def detectar_delimitador(ruta: Path, num_lineas: int = 5) -> str:
    """Detecta el delimitador de un archivo CSV.

    Lee las primeras líneas del archivo y cuenta la frecuencia de
    posibles delimitadores (coma, punto y coma, tabulación).

    Args:
        ruta: Ruta al archivo CSV.
        num_lineas: Número de líneas a muestrear.

    Returns:
        El delimitador detectado (',', ';' o '\\t').

    Raises:
        FileNotFoundError: Si el archivo no existe.
        pd.errors.EmptyDataError: Si el archivo está vacío.
    """
    validar_archivo(ruta)

    with open(ruta, encoding="utf-8") as f:
        primeras_lineas = [f.readline() for _ in range(num_lineas)]

    contadores: dict[str, int] = {",": 0, ";": 0, "\t": 0}
    for linea in primeras_lineas:
        for delim in contadores:
            contadores[delim] += linea.count(delim)

    delimitador = max(contadores, key=contadores.get)
    logger.info("Delimitador detectado: '%s' en %s", delimitador, ruta.name)
    return delimitador


def cargar_csv(ruta: Path, delimitador: str) -> pd.DataFrame:
    """Carga un archivo CSV en un DataFrame.

    Args:
        ruta: Ruta al archivo CSV.
        delimitador: Carácter delimitador usado en el archivo.

    Returns:
        DataFrame con los datos del CSV.

    Raises:
        pd.errors.EmptyDataError: Si el archivo cargado no tiene filas.
    """
    df = pd.read_csv(ruta, delimiter=delimitador)

    if df.empty:
        logger.error("El archivo CSV no contiene datos: %s", ruta)
        raise pd.errors.EmptyDataError(
            f"El archivo CSV no contiene datos: {ruta}"
        )

    logger.info("CSV cargado: %s filas x %s columnas", df.shape[0], df.shape[1])
    return df


def limpiar_nulos(
    df: pd.DataFrame,
    estrategia: DropStrategy,
    valor_imputacion: float | None = None,
) -> pd.DataFrame:
    """Limpia valores nulos según la estrategia indicada.

    Args:
        df: DataFrame original.
        estrategia: Estrategia a aplicar.
            "drop": elimina filas con cualquier valor nulo.
            "impute": reemplaza nulos con ``valor_imputacion``.
        valor_imputacion: Valor para imputación (requerido si
            estrategia es "impute").

    Returns:
        DataFrame sin valores nulos según la estrategia aplicada.

    Raises:
        ValueError: Si la estrategia es "impute" sin valor, o si
            la estrategia no es válida.
    """
    if estrategia == "drop":
        filas_antes = df.shape[0]
        df = df.dropna()
        filas_eliminadas = filas_antes - df.shape[0]
        if filas_eliminadas:
            logger.warning("Se eliminaron %s filas con nulos", filas_eliminadas)
        return df

    if estrategia == "impute":
        if valor_imputacion is None:
            logger.error("Impute solicitado sin valor de imputación")
            raise ValueError(
                "Debe proporcionar 'valor_imputacion' cuando "
                "estrategia_nulos='impute'"
            )
        df = df.fillna(valor_imputacion)
        logger.info("Nulos imputados con valor %s", valor_imputacion)
        return df

    raise ValueError(
        f"Estrategia no válida: '{estrategia}'. Use 'drop' o 'impute'."
    )


def obtener_columnas_numericas(df: pd.DataFrame) -> pd.DataFrame:
    """Selecciona únicamente las columnas numéricas del DataFrame.

    Args:
        df: DataFrame de entrada.

    Returns:
        DataFrame con solo columnas de tipo numérico.
    """
    numericas = df.select_dtypes(include="number")
    logger.debug(
        "Columnas numéricas detectadas: %s", list(numericas.columns)
    )
    return numericas


def calcular_estadisticas(columna: pd.Series) -> dict[str, float]:
    """Calcula estadísticas descriptivas para una serie de valores.

    Args:
        columna: Serie numérica con los datos.

    Returns:
        Diccionario con media, mediana, desviación estándar y
        percentiles 25, 50 y 75.
    """
    valores = columna.dropna()

    if valores.empty:
        logger.warning("Columna sin datos válidos para estadísticas")
        return {
            "media": float("nan"),
            "mediana": float("nan"),
            "desv_estandar": float("nan"),
            "percentil_25": float("nan"),
            "percentil_50": float("nan"),
            "percentil_75": float("nan"),
        }

    desv_estandar = statistics.stdev(valores) if len(valores) > 1 else 0.0

    return {
        "media": statistics.mean(valores),
        "mediana": statistics.median(valores),
        "desv_estandar": desv_estandar,
        "percentil_25": float(valores.quantile(0.25)),
        "percentil_50": float(valores.quantile(0.50)),
        "percentil_75": float(valores.quantile(0.75)),
    }


def procesar_csv(
    ruta: Ruta,
    estrategia_nulos: DropStrategy = "drop",
    valor_imputacion: float | None = None,
) -> pd.DataFrame:
    """Lee, procesa y analiza un archivo CSV.

    Orquesta el flujo completo: validación, detección de delimitador,
    carga, limpieza de nulos, selección de columnas numéricas y
    cálculo de estadísticas descriptivas.

    Args:
        ruta: Ruta al archivo CSV.
        estrategia_nulos: Estrategia para valores nulos.
        valor_imputacion: Valor de imputación (requerido si
            estrategia es "impute").

    Returns:
        DataFrame con estadísticas por columna numérica.

    Raises:
        FileNotFoundError: Si el archivo no existe.
        pd.errors.EmptyDataError: Si el archivo está vacío.
        ValueError: Si la estrategia de nulos es inválida o falta
            el valor de imputación.
    """
    ruta_path = Path(ruta)
    logger.info("Iniciando procesamiento de: %s", ruta_path)

    delimitador = detectar_delimitador(ruta_path)
    df = cargar_csv(ruta_path, delimitador)
    df = limpiar_nulos(df, estrategia_nulos, valor_imputacion)
    df_num = obtener_columnas_numericas(df)

    if df_num.empty:
        logger.warning("No se encontraron columnas numéricas en: %s", ruta_path)
        return df_num

    estadisticas: dict[str, dict[str, float]] = {}
    for col in df_num.columns:
        logger.debug("Calculando estadísticas para: %s", col)
        estadisticas[col] = calcular_estadisticas(df_num[col])

    resultado = pd.DataFrame(estadisticas).T
    resultado.index.name = "columna"
    logger.info(
        "Procesamiento completado: %s columnas analizadas", resultado.shape[0]
    )
    return resultado


def exportar_resultado(
    df: pd.DataFrame,
    ruta_salida: Ruta,
    formato: Literal["csv", "json", "excel"] = "csv",
) -> None:
    """Exporta un DataFrame a un archivo en el formato especificado.

    Args:
        df: DataFrame a exportar.
        ruta_salida: Ruta del archivo de salida.
        formato: Formato de exportación ('csv', 'json', 'excel').

    Raises:
        ValueError: Si el formato no es soportado.
    """
    salida = Path(ruta_salida)
    salida.parent.mkdir(parents=True, exist_ok=True)
    logger.info("Exportando resultado a: %s", salida)

    if formato == "csv":
        df.to_csv(salida, encoding="utf-8")
    elif formato == "json":
        df.to_json(salida, orient="index", force_ascii=False)
    elif formato == "excel":
        df.to_excel(salida)
    else:
        raise ValueError(f"Formato no soportado: '{formato}'")

    logger.info("Exportación completada: %s", salida)


def main(argv: list[str] | None = None) -> None:
    """Punto de entrada desde línea de comandos.

    Parsea argumentos, procesa el CSV y muestra los resultados.

    Args:
        argv: Lista de argumentos (sin el nombre del script).
            Si es ``None``, se usa ``sys.argv[1:]``.

    Uso:
        python process_data.py <ruta_csv>
        python process_data.py <ruta_csv> impute 0
        python process_data.py <ruta_csv> drop --output resultado.csv
        python process_data.py <ruta_csv> --log DEBUG
    """
    if argv is None:
        argv = sys.argv[1:]

    parser = argparse.ArgumentParser(
        description="Procesa y analiza un archivo CSV."
    )
    parser.add_argument("ruta", type=str, help="Ruta al archivo CSV")
    parser.add_argument(
        "estrategia",
        nargs="?",
        default="drop",
        choices=["drop", "impute"],
        help="Estrategia para valores nulos (default: drop)",
    )
    parser.add_argument(
        "valor_imputacion",
        nargs="?",
        type=float,
        default=None,
        help="Valor para imputación (requerido si estrategia=impute)",
    )
    parser.add_argument(
        "--output", "-o",
        type=str,
        default=None,
        help="Ruta de archivo de salida para exportar resultados",
    )
    parser.add_argument(
        "--format", "-f",
        type=str,
        default="csv",
        choices=["csv", "json", "excel"],
        help="Formato de exportación (default: csv)",
    )
    parser.add_argument(
        "--log",
        type=str,
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Nivel de logging (default: INFO)",
    )

    args = parser.parse_args(argv)
    configurar_logger(args.log)

    try:
        resultado = procesar_csv(
            args.ruta,
            estrategia_nulos=args.estrategia,
            valor_imputacion=args.valor_imputacion,
        )

        print(resultado)

        if args.output:
            exportar_resultado(resultado, args.output, args.format)

    except FileNotFoundError as e:
        logger.error(e)
        sys.exit(1)
    except pd.errors.EmptyDataError as e:
        logger.error(e)
        sys.exit(1)
    except ValueError as e:
        logger.error(e)
        sys.exit(1)
    except statistics.StatisticsError as e:
        logger.error("Error estadístico: %s", e)
        sys.exit(1)


if __name__ == "__main__":  # pragma: no cover
    main()
