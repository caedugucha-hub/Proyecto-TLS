import ssl
import socket
import time
import csv
import os
import argparse

def leer_cgroup_memoria():
    rutas = [
        "/sys/fs/cgroup/memory/memory.usage_in_bytes",
        "/sys/fs/cgroup/memory.current",
    ]
    for ruta in rutas:
        if os.path.exists(ruta):
            with open(ruta) as f:
                return int(f.read().strip())
    return -1

def leer_cgroup_cpu():
    rutas = [
        "/sys/fs/cgroup/cpuacct/cpuacct.usage",
        "/sys/fs/cgroup/cpu.stat",
    ]
    if os.path.exists(rutas[0]):
        with open(rutas[0]) as f:
            return int(f.read().strip())
    if os.path.exists(rutas[1]):
        with open(rutas[1]) as f:
            for linea in f:
                if linea.startswith("usage_usec"):
                    return int(linea.split()[1]) * 1000
    return -1

def hacer_handshake(servidor, puerto, cert_ca):
    contexto = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    contexto.load_verify_locations(cert_ca)
    contexto.check_hostname = False

    sock = socket.create_connection((servidor, puerto), timeout=10)
    tls_sock = contexto.wrap_socket(sock, server_hostname=servidor)

    inicio = time.perf_counter()
    tls_sock.do_handshake()
    fin = time.perf_counter()

    tls_sock.close()
    sock.close()
    return (fin - inicio) * 1000

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output",  default="/resultados/resultados.csv")
    parser.add_argument("--label",   default="sin_etiqueta")
    parser.add_argument("--n",       type=int, default=1000)
    parser.add_argument("--servidor",default="tls-servidor")
    parser.add_argument("--puerto",  type=int, default=4433)
    parser.add_argument("--cert",    default="/certs/server.crt")
    args = parser.parse_args()

    os.makedirs(os.path.dirname(args.output), exist_ok=True)

    print(f"Escenario: {args.label} | {args.n} handshakes → {args.output}")
    print("-" * 50)

    resultados = []

    for i in range(1, args.n + 1):
        mem_antes  = leer_cgroup_memoria()
        cpu_antes  = leer_cgroup_cpu()

        duracion_ms = hacer_handshake(args.servidor, args.puerto, args.cert)

        mem_despues = leer_cgroup_memoria()
        cpu_despues = leer_cgroup_cpu()

        fila = {
            "escenario"     : args.label,
            "handshake_num" : i,
            "duracion_ms"   : round(duracion_ms, 4),
            "mem_antes_kb"  : mem_antes   // 1024 if mem_antes  != -1 else -1,
            "mem_despues_kb": mem_despues  // 1024 if mem_despues != -1 else -1,
            "delta_mem_kb"  : (mem_despues - mem_antes) // 1024 if mem_antes != -1 else -1,
            "cpu_delta_ns"  : cpu_despues - cpu_antes if cpu_antes != -1 else -1,
        }
        resultados.append(fila)
        print(f"  [{i:02d}] {duracion_ms:.2f} ms | "
              f"ΔMEM: {fila['delta_mem_kb']} KB | "
              f"ΔCPU: {fila['cpu_delta_ns']} ns")

    with open(args.output, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=resultados[0].keys())
        writer.writeheader()
        writer.writerows(resultados)

    tiempos = [r["duracion_ms"] for r in resultados]
    print("-" * 50)
    print(f"Promedio: {sum(tiempos)/len(tiempos):.2f} ms | "
          f"Min: {min(tiempos):.2f} ms | Max: {max(tiempos):.2f} ms")
    print(f"✓ Guardado en {args.output}")

if __name__ == "__main__":
    main()