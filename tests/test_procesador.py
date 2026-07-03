from pathlib import Path

import pandas as pd
import pytest

from src.logica.procesador import analizar_csv, detectar_delimitador, main


@pytest.fixture
def csv_comas(tmp_path: Path) -> Path:
    """Fixture: CSV con delimitador por comas y 5 filas de datos."""
    ruta = tmp_path / "comas.csv"
    ruta.write_text(
        "nombre,edad,salario\n"
        "Ana,25,50000\n"
        "Luis,30,60000\n"
        "Pepe,22,55000\n"
        "Eva,35,70000\n"
        "Juan,28,65000\n"
    )
    return ruta


@pytest.fixture
def csv_punto_coma(tmp_path: Path) -> Path:
    """Fixture: CSV con delimitador por punto y coma."""
    ruta = tmp_path / "puntocoma.csv"
    ruta.write_text(
        "nombre;edad;salario\n"
        "Ana;25;50000\n"
        "Luis;30;60000\n"
        "Pepe;22;55000\n"
    )
    return ruta


@pytest.fixture
def csv_tab(tmp_path: Path) -> Path:
    """Fixture: CSV con delimitador por tabulación."""
    ruta = tmp_path / "tab.csv"
    ruta.write_text(
        "nombre\tedad\tsalario\n"
        "Ana\t25\t50000\n"
        "Luis\t30\t60000\n"
    )
    return ruta


@pytest.fixture
def csv_con_nulos(tmp_path: Path) -> Path:
    """Fixture: CSV con valores nulos en varias columnas."""
    ruta = tmp_path / "nulos.csv"
    ruta.write_text(
        "nombre,edad,salario\n"
        "Ana,25,50000\n"
        "Luis,,\n"
        "Pepe,22,55000\n"
        "Eva,,70000\n"
        "Juan,28,\n"
    )
    return ruta


@pytest.fixture
def csv_solo_texto(tmp_path: Path) -> Path:
    """Fixture: CSV sin columnas numéricas (solo texto)."""
    ruta = tmp_path / "texto.csv"
    ruta.write_text(
        "a,b,c\n"
        "x,y,z\n"
        "p,q,r\n"
    )
    return ruta


@pytest.fixture
def csv_vacio(tmp_path: Path) -> Path:
    """Fixture: CSV completamente vacío (0 bytes)."""
    ruta = tmp_path / "vacio.csv"
    ruta.write_text("")
    return ruta


@pytest.fixture
def csv_solo_encabezados(tmp_path: Path) -> Path:
    """Fixture: CSV con solo encabezados, sin filas de datos."""
    ruta = tmp_path / "encabezados.csv"
    ruta.write_text("a,b,c\n")
    return ruta


@pytest.fixture
def csv_una_columna(tmp_path: Path) -> Path:
    """Fixture: CSV con una sola columna numérica y 3 filas."""
    ruta = tmp_path / "una_col.csv"
    ruta.write_text("valor\n10\n20\n30\n")
    return ruta


@pytest.fixture
def csv_columna_texto_y_numerica(tmp_path: Path) -> Path:
    """Fixture: CSV con columnas mixtas (texto + numéricas)."""
    ruta = tmp_path / "mixto.csv"
    ruta.write_text(
        "nombre,edad,salario\n"
        "Ana,25,50000\n"
        "Luis,30,60000\n"
    )
    return ruta


# ------------------------------------------------------------------
# detectar_delimitador
# ------------------------------------------------------------------


class TestDetectarDelimitador:
    """Tests para la función :func:`detectar_delimitador`."""

    def test_detecta_comas(self, csv_comas: Path):
        """Debe detectar coma como delimitador en CSV con comas."""
        assert detectar_delimitador(csv_comas) == ","

    def test_detecta_punto_coma(self, csv_punto_coma: Path):
        """Debe detectar punto y coma como delimitador."""
        assert detectar_delimitador(csv_punto_coma) == ";"

    def test_detecta_tab(self, csv_tab: Path):
        """Debe detectar tabulación como delimitador."""
        assert detectar_delimitador(csv_tab) == "\t"

    def test_archivo_inexistente(self):
        """Debe lanzar FileNotFoundError si el archivo no existe."""
        with pytest.raises(FileNotFoundError):
            detectar_delimitador(Path("no_existe.csv"))

    def test_archivo_vacio(self, csv_vacio: Path):
        """Debe lanzar EmptyDataError si el archivo está vacío."""
        with pytest.raises(pd.errors.EmptyDataError):
            detectar_delimitador(csv_vacio)


# ------------------------------------------------------------------
# analizar_csv — casos felices
# ------------------------------------------------------------------


class TestAnalizarCSVHappyPath:
    """Tests de funcionamiento normal de :func:`analizar_csv`."""

    def test_csv_comas(self, csv_comas: Path):
        """Procesa CSV con delimitador por comas."""
        df = analizar_csv(csv_comas)
        assert list(df.index) == ["edad", "salario"]
        assert round(df.loc["edad", "media"], 2) == 28.0
        assert df.loc["edad", "mediana"] == 28.0
        assert df.loc["salario", "mediana"] == 60000.0

    def test_csv_punto_coma(self, csv_punto_coma: Path):
        """Procesa CSV con delimitador por punto y coma."""
        df = analizar_csv(csv_punto_coma)
        assert list(df.index) == ["edad", "salario"]

    def test_csv_tab(self, csv_tab: Path):
        """Procesa CSV con delimitador por tabulación."""
        df = analizar_csv(csv_tab)
        assert list(df.index) == ["edad", "salario"]

    def test_estadisticas_correctas(self, csv_comas: Path):
        """Verifica que media, mediana, desv_estándar y percentiles sean correctos."""
        df = analizar_csv(csv_comas)
        edades = [25.0, 30.0, 22.0, 35.0, 28.0]
        import statistics

        assert df.loc["edad", "media"] == statistics.mean(edades)
        assert df.loc["edad", "mediana"] == statistics.median(edades)
        assert round(df.loc["edad", "desv_estandar"], 4) == round(
            statistics.stdev(edades), 4
        )
        assert df.loc["edad", "percentil_25"] == pd.Series(edades).quantile(0.25)
        assert df.loc["edad", "percentil_50"] == pd.Series(edades).quantile(0.50)
        assert df.loc["edad", "percentil_75"] == pd.Series(edades).quantile(0.75)

    def test_una_columna(self, csv_una_columna: Path):
        """Procesa CSV con una sola columna numérica."""
        df = analizar_csv(csv_una_columna)
        assert list(df.index) == ["valor"]
        assert df.loc["valor", "media"] == 20.0

    def test_solo_columnas_texto_retorna_vacio(self, csv_solo_texto: Path):
        """Retorna DataFrame vacío cuando no hay columnas numéricas."""
        df = analizar_csv(csv_solo_texto)
        assert df.empty
        assert list(df.columns) == []


# ------------------------------------------------------------------
# analizar_csv — valores nulos
# ------------------------------------------------------------------


class TestAnalizarCSVConNulos:
    """Tests de manejo de valores nulos en :func:`analizar_csv`."""

    def test_drop_elimina_filas_con_nulos(self, csv_con_nulos: Path):
        """Elimina filas con nulos y calcula stats con los datos restantes."""
        df = analizar_csv(csv_con_nulos, estrategia_nulos="drop")
        assert list(df.index) == ["edad", "salario"]
        assert df.loc["edad", "media"] == 23.5

    def test_impute_con_valor(self, csv_con_nulos: Path):
        """Imputa nulos con el valor proporcionado."""
        df = analizar_csv(csv_con_nulos, estrategia_nulos="impute", valor_imputacion=0)
        esperado_edad = (25 + 0 + 22 + 0 + 28) / 5
        assert df.loc["edad", "media"] == esperado_edad

    def test_impute_sin_valor_lanza_error(self, csv_con_nulos: Path):
        """Lanza ValueError si se pide imputar sin proporcionar valor."""
        with pytest.raises(
            ValueError, match="Debe proporcionar 'valor_imputacion'"
        ):
            analizar_csv(csv_con_nulos, estrategia_nulos="impute")


# ------------------------------------------------------------------
# analizar_csv — casos de error
# ------------------------------------------------------------------


class TestAnalizarCSVErrores:
    """Tests de condiciones de error en :func:`analizar_csv`."""

    def test_archivo_inexistente(self):
        """Lanza FileNotFoundError si la ruta no existe."""
        with pytest.raises(FileNotFoundError):
            analizar_csv("archivo_que_no_existe.csv")

    def test_archivo_vacio(self, csv_vacio: Path):
        """Lanza EmptyDataError si el archivo está vacío."""
        with pytest.raises(pd.errors.EmptyDataError):
            analizar_csv(csv_vacio)

    def test_archivo_solo_encabezados(self, csv_solo_encabezados: Path):
        """Lanza EmptyDataError si solo hay encabezados (sin datos)."""
        with pytest.raises(pd.errors.EmptyDataError):
            analizar_csv(csv_solo_encabezados)

    def test_estrategia_invalida(self, csv_comas: Path):
        """Lanza ValueError si la estrategia no es 'drop' ni 'impute'."""
        with pytest.raises(ValueError, match="Estrategia no válida"):
            analizar_csv(csv_comas, estrategia_nulos="invalida")

    def test_impute_sin_valor_lanza_error(self, csv_con_nulos: Path):
        """Lanza ValueError en estrategia impute sin valor de imputación."""
        with pytest.raises(ValueError, match="Debe proporcionar 'valor_imputacion'"):
            analizar_csv(csv_con_nulos, estrategia_nulos="impute")


# ------------------------------------------------------------------
# analizar_csv — mocks
# ------------------------------------------------------------------


class TestAnalizarCSVMocks:
    """Tests con uso de mocks para aislar componentes."""

    def test_mock_detectar_delimitador_retorna_coma(
        self, mocker, csv_punto_coma: Path
    ):
        """Mockea `detectar_delimitador` para forzar un delimitador específico."""
        mock = mocker.patch(
            "src.logica.procesador.detectar_delimitador", return_value=";"
        )
        df = analizar_csv(csv_punto_coma)
        mock.assert_called_once()
        assert list(df.index) == ["edad", "salario"]

    def test_mock_read_csv_controlado(self, mocker):
        """Mockea `pd.read_csv` para probar estadísticas con datos controlados."""
        datos_mock = pd.DataFrame({"a": [1, 2, 3], "b": [4, 5, 6]})
        mocker.patch(
            "src.logica.procesador.detectar_delimitador", return_value=","
        )
        mocker.patch("pandas.read_csv", return_value=datos_mock)

        df = analizar_csv("cualquier.csv")
        assert df.loc["a", "media"] == 2.0
        assert df.loc["b", "media"] == 5.0

    def test_mock_read_csv_vacio_lanza_error(self, mocker):
        """Mockea `pd.read_csv` con DataFrame vacío y verifica error."""
        datos_mock = pd.DataFrame()
        mocker.patch(
            "src.logica.procesador.detectar_delimitador", return_value=","
        )
        mocker.patch("pandas.read_csv", return_value=datos_mock)

        with pytest.raises(pd.errors.EmptyDataError):
            analizar_csv("vacio_mockeado.csv")

    def test_mock_file_not_found(self, mocker):
        """Mockea FileNotFoundError en detección de delimitador."""
        mocker.patch(
            "src.logica.procesador.detectar_delimitador",
            side_effect=FileNotFoundError("mock"),
        )
        with pytest.raises(FileNotFoundError):
            analizar_csv("no_existe.csv")

    def test_mock_estrategia_impute_sin_valor(self, mocker, csv_con_nulos: Path):
        """Mockea delimitador y verifica error impute sin valor."""
        mocker.patch(
            "src.logica.procesador.detectar_delimitador", return_value=","
        )
        with pytest.raises(ValueError, match="Debe proporcionar 'valor_imputacion'"):
            analizar_csv(csv_con_nulos, estrategia_nulos="impute")


# ------------------------------------------------------------------
# Main block
# ------------------------------------------------------------------


class TestMain:
    """Tests para el punto de entrada :func:`main`."""

    def test_main_con_ruta(self, csv_comas: Path, capsys):
        """Ejecuta main con ruta y verifica que imprima las columnas."""
        main([str(csv_comas)])
        salida = capsys.readouterr().out
        assert "edad" in salida
        assert "salario" in salida

    def test_main_con_impute(self, csv_con_nulos: Path, capsys):
        """Ejecuta main con ruta + estrategia impute."""
        main([str(csv_con_nulos), "impute", "0"])
        salida = capsys.readouterr().out
        assert "edad" in salida

    def test_main_sin_argumentos(self, capsys):
        """Sin argumentos debe mostrar uso y salir con código 1."""
        with pytest.raises(SystemExit) as exc:
            main([])
        assert exc.value.code == 1
        salida = capsys.readouterr().out
        assert "Uso:" in salida

    def test_main_sin_argv(self, csv_comas: Path, capsys):
        """Llama main() sin argv explícito (usa sys.argv internamente)."""
        import sys as sys_mod

        original = sys_mod.argv.copy()
        sys_mod.argv = ["procesador.py", str(csv_comas)]
        try:
            main()
            salida = capsys.readouterr().out
            assert "edad" in salida
        finally:
            sys_mod.argv = original
