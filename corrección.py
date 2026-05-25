import pandas as pd
import os
import glob

CARPETA_RESULTADOS = "resultados"

archivos = glob.glob(os.path.join(CARPETA_RESULTADOS, "*.csv"))

print(f"Encontrados {len(archivos)} archivos CSV")

for ruta in archivos:
    df = pd.read_csv(ruta)
    df["duracion_ms"] = df["duracion_ms"] * 1000
    df.to_csv(ruta, index=False)
    print(f"  Actualizado: {ruta}")

print("\nListo! Todos los tiempos multiplicados x1000")
