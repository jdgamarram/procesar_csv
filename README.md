# Procesador CSV

Herramienta en Python para leer, analizar y calcular estadísticas descriptivas de archivos CSV con detección automática de delimitadores.

## Requisitos

- Python 3.10 o superior
- [pandas](https://pandas.pydata.org/) >= 2.0

Dependencias de desarrollo (tests):

- [pytest](https://docs.pytest.org/) >= 7
- [pytest-mock](https://pytest-mock.readthedocs.io/) >= 3
- [pytest-cov](https://github.com/pytest-dev/pytest-cov) >= 4 (opcional, para cobertura)

## Instalación

```bash
# Clonar o copiar el proyecto
cd prorcesar_csv

# Instalar dependencias
pip install pandas

# Opcional: instalar dependencias de desarrollo
pip install pytest pytest-mock pytest-cov
```

## Uso

### Desde línea de comandos

```bash
python src/logica/procesador.py datos.csv
python src/logica/procesador.py datos.csv impute 0
python src/logica/procesador.py datos.csv drop
```

### Como módulo

```bash
python -m src.logica.procesador datos.csv
```

### Desde código Python

```python
from src.logica.procesador import analizar_csv

# Estadísticas eliminando filas con nulos
resultado = analizar_csv("datos.csv", estrategia_nulos="drop")
print(resultado)

# Estadísticas imputando nulos con 0
resultado = analizar_csv("datos.csv", estrategia_nulos="impute", valor_imputacion=0)
print(resultado)
```

## Ejemplo

`datos.csv`:

```csv
nombre,edad,salario
Ana,25,50000
Luis,30,60000
Pepe,22,55000
Eva,35,70000
Juan,28,65000
```

```bash
python src/logica/procesador.py datos.csv
```

Salida:

```
           media  mediana  desv_estandar  percentil_25  percentil_50  percentil_75
columna
edad        28.0     28.0       4.743416         25.0          28.0          30.0
salario  60000.0  60000.0   7905.694150      55000.0       60000.0       65000.0
```

## Funciones

### `detectar_delimitador(ruta, num_lineas=5)`

Detecta automáticamente si el delimitador es coma (`,`), punto y coma (`;`) o tabulación (`\t`) muestreando las primeras líneas del archivo.

### `analizar_csv(ruta, estrategia_nulos="drop", valor_imputacion=None)`

Lee el CSV, aplica la estrategia de nulos y calcula media, mediana, desviación estándar y percentiles (25, 50, 75) para cada columna numérica.

### `main(argv=None)`

Punto de entrada para línea de comandos. Acepta ruta, estrategia de nulos y valor de imputación opcional.

## Tests

```bash
# Ejecutar todos los tests
python -m pytest tests/ -v

# Con reporte de cobertura
python -m pytest tests/ --cov=src.logica.procesador --cov-report=term-missing
```

## Estructura del proyecto

```
prorcesar_csv/
├── src/
│   └── logica/
│       ├── __init__.py
│       └── procesador.py
├── tests/
│   ├── __init__.py
│   └── test_procesador.py
└── README.md
```
