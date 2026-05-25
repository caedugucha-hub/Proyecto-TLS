
import subprocess
import time
import os

from itertools import product

# Configuración centralizada
CPU_VALUES = ["0.25", "0.15", "0.05"]
MEM_VALUES = ["16m", "32m", "64m"]

ESCENARIOS = []

# Baseline
ESCENARIOS.append({
    "nombre": "baseline",
    "cpus": None,
    "mem": None
})

# Solo CPU
for cpu in CPU_VALUES:
    nombre_cpu = cpu.replace(".", "")
    ESCENARIOS.append({
        "nombre": f"cpu_{nombre_cpu}",
        "cpus": cpu,
        "mem": None
    })

# Solo MEM
for mem in MEM_VALUES:
    mem_num = mem.replace("m", "").zfill(3)
    ESCENARIOS.append({
        "nombre": f"mem_{mem_num}m",
        "cpus": None,
        "mem": mem
    })

# Combinaciones CPU + MEM
for cpu, mem in product(CPU_VALUES, MEM_VALUES):
    nombre_cpu = cpu.replace(".", "")
    mem_num = mem.replace("m", "").zfill(3)

    ESCENARIOS.append({
        "nombre": f"cpu{nombre_cpu}_mem{mem_num}m",
        "cpus": cpu,
        "mem": mem
    })


COMPOSE_TEMPLATE = """\
networks:
  tls-net:
    driver: bridge

services:
  servidor:
    build: ./servidor
    container_name: tls-servidor
    networks:
      - tls-net
    volumes:
      - ./certs:/certs:ro
    ports:
      - "4433:4433"

  cliente:
    build: ./cliente
    container_name: tls-cliente
    networks:
      - tls-net
    volumes:
      - ./certs:/certs:ro
      - ./resultados:/resultados
    depends_on:
      - servidor
{restricciones_cliente}"""

def generar_restricciones(cpus, mem):
    lineas = ""
    if cpus:
        lineas += f'    cpus: "{cpus}"\n'
    if mem:
        lineas += f'    mem_limit: {mem}\n'
    return lineas

def escribir_compose(cpus, mem):
    restricciones = generar_restricciones(cpus, mem)
    contenido = COMPOSE_TEMPLATE.format(restricciones_cliente=restricciones)
    with open("docker-compose.yml", "w") as f:
        f.write(contenido)

def correr(cmd):
    subprocess.run(cmd, shell=True, check=True)

def main():
    os.makedirs("resultados", exist_ok=True)

    for escenario in ESCENARIOS:
        nombre = escenario["nombre"]
        cpus   = escenario["cpus"]
        mem    = escenario["mem"]

        print(f"\n{'='*50}")
        print(f"  Escenario: {nombre}")
        print(f"  CPU cliente: {cpus or 'sin limite'}  |  MEM cliente: {mem or 'sin limite'}")
        print(f"{'='*50}")

        escribir_compose(cpus, mem)

        correr("docker compose down")
        correr("docker compose up -d --build")

        print("  Esperando que el servidor arranque...")
        time.sleep(5)

        correr("docker cp cliente\\medir_tls.py tls-cliente:/app/medir_tls.py")

        correr(
            f'docker exec tls-cliente python /app/medir_tls.py '
            f'--output /resultados/{nombre}.csv '
            f'--label "{nombre}"'
        )

        print(f"  CSV guardado: resultados/{nombre}.csv")

    correr("docker compose down")
    print("\n Experimento completo. CSVs en la carpeta resultados/")

if __name__ == "__main__":
    main()
