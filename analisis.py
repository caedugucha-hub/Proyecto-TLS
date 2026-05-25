import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os
from itertools import product

CARPETA_RESULTADOS = "resultados"
CARPETA_GRAFICAS   = "graficas"

CPU_VALUES = ["0.25", "0.15", "0.05"]
MEM_VALUES = ["16m", "32m", "64m"]

# Construir lista de escenarios igual que en experimento.py
ESCENARIOS_ORDEN = ["baseline"]

for cpu in CPU_VALUES:
    nombre_cpu = cpu.replace(".", "")
    ESCENARIOS_ORDEN.append(f"cpu_{nombre_cpu}")

for mem in MEM_VALUES:
    mem_num = mem.replace("m", "").zfill(3)
    ESCENARIOS_ORDEN.append(f"mem_{mem_num}m")

for cpu, mem in product(CPU_VALUES, MEM_VALUES):
    nombre_cpu = cpu.replace(".", "")
    mem_num = mem.replace("m", "").zfill(3)
    ESCENARIOS_ORDEN.append(f"cpu{nombre_cpu}_mem{mem_num}m")

ETIQUETAS = {"baseline": "Baseline\n(sin limites)"}
for cpu in CPU_VALUES:
    nombre_cpu = cpu.replace(".", "")
    ETIQUETAS[f"cpu_{nombre_cpu}"] = f"CPU {int(float(cpu)*100)}%"
for mem in MEM_VALUES:
    mem_num = mem.replace("m", "").zfill(3)
    ETIQUETAS[f"mem_{mem_num}m"] = f"MEM {mem.upper()}"
for cpu, mem in product(CPU_VALUES, MEM_VALUES):
    nombre_cpu = cpu.replace(".", "")
    mem_num = mem.replace("m", "").zfill(3)
    ETIQUETAS[f"cpu{nombre_cpu}_mem{mem_num}m"] = f"CPU {int(float(cpu)*100)}%\n+MEM {mem.upper()}"

# Colores: 1 baseline + 3 cpu + 3 mem + 9 combinaciones = 16
COLORES = [
    "#607D8B",                          # baseline (gris azulado)
    "#EF5350","#E53935","#B71C1C",      # solo CPU (rojos)
    "#66BB6A","#43A047","#1B5E20",      # solo MEM (verdes)
    "#FFA726","#FB8C00","#E65100",      # cpu+mem fila 1
    "#AB47BC","#8E24AA","#6A1B9A",      # cpu+mem fila 2
    "#29B6F6","#0288D1","#01579B",      # cpu+mem fila 3
]

def cargar_datos():
    dfs = []
    for nombre in ESCENARIOS_ORDEN:
        ruta = os.path.join(CARPETA_RESULTADOS, f"{nombre}.csv")
        if os.path.exists(ruta):
            dfs.append(pd.read_csv(ruta))
        else:
            print(f"  Advertencia: no se encontro {ruta}")
    return pd.concat(dfs, ignore_index=True)

def resumen_estadistico(df):
    print("\n" + "="*75)
    print(f"{'RESUMEN ESTADISTICO':^75}")
    print("="*75)
    print(f"{'Escenario':<25} {'Media(ms)':>10} {'Min(ms)':>10} {'Max(ms)':>10} {'Std(ms)':>10}")
    print("-"*75)
    for nombre in ESCENARIOS_ORDEN:
        sub = df[df["escenario"] == nombre]["duracion_ms"]
        if len(sub) > 0:
            print(f"{nombre:<25} {sub.mean():>10.4f} {sub.min():>10.4f} {sub.max():>10.4f} {sub.std():>10.4f}")
    print("="*75)

def grafica_tiempo(df, ax):
    datos = [df[df["escenario"] == e]["duracion_ms"].values for e in ESCENARIOS_ORDEN]
    bp = ax.boxplot(datos, patch_artist=True)
    for patch, color in zip(bp["boxes"], COLORES):
        patch.set_facecolor(color)
        patch.set_alpha(0.7)
    ax.set_title("Tiempo de Handshake TLS por Escenario", fontsize=12, fontweight="bold")
    ax.set_ylabel("Duracion (ms)")
    ax.set_xticks(range(1, len(ESCENARIOS_ORDEN) + 1))
    ax.set_xticklabels([ETIQUETAS[e] for e in ESCENARIOS_ORDEN], fontsize=6, rotation=15)
    ax.grid(axis="y", alpha=0.3)

def grafica_memoria(df, ax):
    medias, errores = [], []
    for e in ESCENARIOS_ORDEN:
        sub = df[df["escenario"] == e]["delta_mem_kb"]
        sub = sub[sub >= 0]
        medias.append(sub.mean() if len(sub) > 0 else 0)
        errores.append(sub.std() if len(sub) > 0 else 0)
    x = range(len(ESCENARIOS_ORDEN))
    ax.bar(x, medias, yerr=errores, capsize=3, color=COLORES, alpha=0.7, edgecolor="black", linewidth=0.5)
    ax.set_title("Uso de Memoria por Handshake (DMEM)", fontsize=12, fontweight="bold")
    ax.set_ylabel("Delta Memoria (KB)")
    ax.set_xticks(list(x))
    ax.set_xticklabels([ETIQUETAS[e] for e in ESCENARIOS_ORDEN], fontsize=6, rotation=15)
    ax.grid(axis="y", alpha=0.3)

def grafica_cpu(df, ax):
    medias, errores = [], []
    for e in ESCENARIOS_ORDEN:
        sub = df[df["escenario"] == e]["cpu_delta_ns"]
        sub = sub[sub >= 0] / 1_000_000
        medias.append(sub.mean() if len(sub) > 0 else 0)
        errores.append(sub.std() if len(sub) > 0 else 0)
    x = range(len(ESCENARIOS_ORDEN))
    ax.bar(x, medias, yerr=errores, capsize=3, color=COLORES, alpha=0.7, edgecolor="black", linewidth=0.5)
    ax.set_title("Tiempo de CPU por Handshake (DCPU)", fontsize=12, fontweight="bold")
    ax.set_ylabel("Delta CPU (ms)")
    ax.set_xticks(list(x))
    ax.set_xticklabels([ETIQUETAS[e] for e in ESCENARIOS_ORDEN], fontsize=6, rotation=15)
    ax.grid(axis="y", alpha=0.3)

def grafica_3d(df):
    from mpl_toolkits.mplot3d import Axes3D

    fig = plt.figure(figsize=(12, 8))
    ax = fig.add_subplot(111, projection='3d')

    # Solo escenarios con ambas restricciones + baseline
    cpu_vals_num  = [float(c) for c in CPU_VALUES]
    mem_vals_num  = [int(m.replace("m","")) for m in MEM_VALUES]

    xs, ys, zs, colores = [], [], [], []

    # Baseline en (0, 0)
    sub = df[df["escenario"] == "baseline"]["duracion_ms"]
    xs.append(0); ys.append(0); zs.append(sub.mean())
    colores.append("#607D8B")

    # Solo CPU (mem=0)
    for cpu in CPU_VALUES:
        nombre_cpu = cpu.replace(".", "")
        sub = df[df["escenario"] == f"cpu_{nombre_cpu}"]["duracion_ms"]
        if len(sub) > 0:
            xs.append(float(cpu)); ys.append(0); zs.append(sub.mean())
            colores.append("#EF5350")

    # Solo MEM (cpu=0)
    for mem in MEM_VALUES:
        mem_num = mem.replace("m","").zfill(3)
        sub = df[df["escenario"] == f"mem_{mem_num}m"]["duracion_ms"]
        if len(sub) > 0:
            xs.append(0); ys.append(int(mem.replace("m",""))); zs.append(sub.mean())
            colores.append("#66BB6A")

    # Combinaciones CPU + MEM
    for cpu, mem in product(CPU_VALUES, MEM_VALUES):
        nombre_cpu = cpu.replace(".", "")
        mem_num = mem.replace("m","").zfill(3)
        sub = df[df["escenario"] == f"cpu{nombre_cpu}_mem{mem_num}m"]["duracion_ms"]
        if len(sub) > 0:
            xs.append(float(cpu))
            ys.append(int(mem.replace("m","")))
            zs.append(sub.mean())
            colores.append("#29B6F6")

    xs = np.array(xs)
    ys = np.array(ys)
    zs = np.array(zs)

    scatter = ax.scatter(xs, ys, zs, c=colores, s=120, edgecolors="black", linewidth=0.5, zorder=5)

    # Superficie interpolada para los puntos de combinaciones
    from scipy.interpolate import griddata
    if len(xs) >= 4:
        xi = np.linspace(xs.min(), xs.max(), 30)
        yi = np.linspace(ys.min(), ys.max(), 30)
        xi, yi = np.meshgrid(xi, yi)
        zi = griddata((xs, ys), zs, (xi, yi), method="linear")
        ax.plot_surface(xi, yi, zi, alpha=0.3, cmap="coolwarm", edgecolor="none")

    ax.set_xlabel("CPU limit (fraccion de nucleo)", labelpad=10)
    ax.set_ylabel("Memoria limit (MB)", labelpad=10)
    ax.set_zlabel("Media duracion handshake (ms)", labelpad=10)
    ax.set_title("Degradacion de TLS en funcion de\nrestricciones de CPU y Memoria", fontsize=13, fontweight="bold")

    # Leyenda manual
    from matplotlib.lines import Line2D
    leyenda = [
        Line2D([0],[0], marker='o', color='w', markerfacecolor='#607D8B', markersize=10, label='Baseline'),
        Line2D([0],[0], marker='o', color='w', markerfacecolor='#EF5350', markersize=10, label='Solo CPU'),
        Line2D([0],[0], marker='o', color='w', markerfacecolor='#66BB6A', markersize=10, label='Solo MEM'),
        Line2D([0],[0], marker='o', color='w', markerfacecolor='#29B6F6', markersize=10, label='CPU + MEM'),
    ]
    ax.legend(handles=leyenda, loc="upper right")

    plt.tight_layout()
    ruta = os.path.join(CARPETA_GRAFICAS, "analisis_3d.png")
    plt.savefig(ruta, dpi=300, bbox_inches="tight")
    print(f"  Grafica 3D guardada: {ruta}")
    plt.close()

def main():
    os.makedirs(CARPETA_GRAFICAS, exist_ok=True)
    print("Cargando datos...")
    df = cargar_datos()
    print(f"  {len(df)} registros de {df['escenario'].nunique()} escenarios")
    resumen_estadistico(df)
    print("\nGenerando graficas...")
    fig, axes = plt.subplots(3, 1, figsize=(16, 18))
    fig.suptitle("TLS Clasico en Clientes con Recursos Limitados\nAnalisis Comparativo de Handshakes",
                 fontsize=14, fontweight="bold", y=0.98)
    grafica_tiempo(df, axes[0])
    grafica_memoria(df, axes[1])
    grafica_cpu(df, axes[2])
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    ruta = os.path.join(CARPETA_GRAFICAS, "analisis_tls.png")
    plt.savefig(ruta, dpi=300, bbox_inches="tight")
    print(f"  Grafica guardada: {ruta}")
    resumen = []
    for nombre in ESCENARIOS_ORDEN:
        sub = df[df["escenario"] == nombre]
        if len(sub) > 0:
            resumen.append({
                "escenario"   : nombre,
                "media_ms"    : round(sub["duracion_ms"].mean(), 4),
                "min_ms"      : round(sub["duracion_ms"].min(), 4),
                "max_ms"      : round(sub["duracion_ms"].max(), 4),
                "std_ms"      : round(sub["duracion_ms"].std(), 4),
                "media_mem_kb": round(sub[sub["delta_mem_kb"] >= 0]["delta_mem_kb"].mean(), 2),
                "media_cpu_ms": round(sub[sub["cpu_delta_ns"] >= 0]["cpu_delta_ns"].mean() / 1_000_000, 4),
            })
    pd.DataFrame(resumen).to_csv(
        os.path.join(CARPETA_GRAFICAS, "resumen_estadistico.csv"), index=False)
    print("  Resumen guardado: graficas/resumen_estadistico.csv")
    grafica_3d(df)
    print("\nAnalisis completo!")

if __name__ == "__main__":
    main()