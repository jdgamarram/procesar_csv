import pandas as pd
import numpy as np

# Crear CSV de prueba
datos = pd.DataFrame({
    "nombre": ["Ana", "Luis", "Pepe", "Eva", "Juan"],
    "edad": [25, 30, np.nan, 22, 35],
    "salario": [50000, 60000, 55000, None, 70000],
})
datos.to_csv("ejemplo.csv", sep=",", index=False)
print("CSV de prueba creado: ejemplo.csv")
