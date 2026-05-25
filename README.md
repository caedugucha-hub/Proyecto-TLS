# Evaluación del desempeño de TLS en clientes con recursos limitados

Análisis experimental del handshake TLS bajo restricciones artificiales de CPU y memoria, usando contenedores Docker.

**Materia:** Uso de Álgebras Modernas para Criptografía y Seguridad  
**Integrantes:** Carlos Eduardo Gutiérrez Cházaro · Mariana Villafranca Orozco · Mauricio Ramos Clorio  
**Profesores:** Eliseo Sarmiento Rosales · Fernando Vallejo Aguirre

---

## ¿Qué hace este proyecto?

Construye un laboratorio controlado con dos contenedores Docker:

- **Servidor TLS** — levanta un servidor con OpenSSL en el puerto 4433, sin restricciones de recursos.
- **Cliente TLS** — ejecuta N handshakes TLS, mide duración, consumo de CPU y memoria, y guarda los resultados en CSV.

El cliente puede correr con restricciones artificiales de CPU y memoria para simular dispositivos limitados (IoT, embebidos, etc.).

---

## Requisitos

Antes de empezar, asegúrate de tener instalado:

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (incluye Docker Compose)
- [Python 3.8+](https://www.python.org/downloads/)
- Las siguientes librerías de Python:

```bash
pip install pandas matplotlib scipy numpy
```

---

## Instalación

### 1. Clonar el repositorio

```bash
git clone https://github.com/caedugucha-hub/Proyecto-TLS.git
cd Proyecto-TLS
```

### 2. Crear las carpetas necesarias (si no existen)

```bash
mkdir -p resultados graficas
```

---

## Uso

### Opción A — Correr un solo escenario manualmente

Edita el archivo `docker-compose.yml` y ajusta los parámetros del cliente:

```yaml
cliente:
  cpus: "0.25"      # fracción de CPU (0.05 = 5%, 0.25 = 25%, quitar línea = sin límite)
  mem_limit: 64m    # límite de memoria (16m, 32m, 64m, quitar línea = sin límite)
```

Luego ejecuta:

```bash
docker compose up --build
```

Los resultados se guardan automáticamente en `resultados/`.

### Opción B — Correr todos los escenarios automáticamente (recomendado)

Este comando ejecuta los 16 escenarios definidos uno por uno y guarda un CSV por cada uno:

```bash
python experimento.py
```

> ⚠️ Este proceso puede tardar varios minutos dependiendo de tu computadora, especialmente los escenarios con CPU muy baja (`cpu_005`).

### Opción C — Generar las gráficas y estadísticas

Una vez que tengas los CSVs en la carpeta `resultados/`, ejecuta:

```bash
python analisis.py
```

Esto genera en la carpeta `graficas/`:
- `analisis_tls.png` — boxplot, uso de memoria y CPU por escenario
- `analisis_3d.png` — superficie 3D de degradación en función de CPU y memoria
- `resumen_estadistico.csv` — tabla con media, min, max y desviación estándar por escenario

---

## Escenarios disponibles

El experimento corre automáticamente 16 escenarios:

| Tipo | Escenario | CPU | Memoria |
|------|-----------|-----|---------|
| Referencia | `baseline` | sin límite | sin límite |
| Solo CPU | `cpu_025` | 25% | sin límite |
| Solo CPU | `cpu_015` | 15% | sin límite |
| Solo CPU | `cpu_005` | 5% | sin límite |
| Solo memoria | `mem_016m` | sin límite | 16 MB |
| Solo memoria | `mem_032m` | sin límite | 32 MB |
| Solo memoria | `mem_064m` | sin límite | 64 MB |
| Combinado | `cpu025_mem016m` | 25% | 16 MB |
| Combinado | `cpu025_mem032m` | 25% | 32 MB |
| Combinado | `cpu025_mem064m` | 25% | 64 MB |
| Combinado | `cpu015_mem016m` | 15% | 16 MB |
| Combinado | `cpu015_mem032m` | 15% | 32 MB |
| Combinado | `cpu015_mem064m` | 15% | 64 MB |
| Combinado | `cpu005_mem016m` | 5% | 16 MB |
| Combinado | `cpu005_mem032m` | 5% | 32 MB |
| Combinado | `cpu005_mem064m` | 5% | 64 MB |

---

## Métricas registradas

Cada CSV contiene las siguientes columnas por handshake:

| Columna | Descripción |
|---------|-------------|
| `escenario` | Nombre del escenario |
| `handshake_num` | Número de intento (1 a N) |
| `duracion_ms` | Tiempo total del handshake en milisegundos |
| `mem_antes_kb` | Memoria del proceso antes del handshake (KB) |
| `mem_despues_kb` | Memoria del proceso después del handshake (KB) |
| `delta_mem_kb` | Diferencia de memoria durante el handshake (KB) |
| `cpu_delta_ns` | CPU consumida durante el handshake (nanosegundos) |

---

## Estructura del proyecto

```
Proyecto-TLS/
├── certs/
│   ├── server.crt          # Certificado público del servidor
│   └── server.key          # Clave privada del servidor
├── cliente/
│   ├── Dockerfile          # Imagen del cliente (Python 3.11)
│   └── medir_tls.py        # Script que ejecuta y mide los handshakes
├── servidor/
│   └── Dockerfile          # Imagen del servidor (Alpine + OpenSSL)
├── resultados/             # CSVs generados por cada escenario
├── graficas/               # Gráficas y resumen estadístico
├── docker-compose.yml      # Configuración de los contenedores
├── experimento.py          # Automatiza todos los escenarios
└── analisis.py             # Procesa CSVs y genera gráficas
```

---

## Cómo funciona internamente

1. `experimento.py` genera un `docker-compose.yml` por cada escenario con los límites de CPU y RAM correspondientes.
2. Levanta los dos contenedores en una red interna llamada `tls-net`.
3. El servidor corre `openssl s_server` en el puerto 4433 con el certificado local.
4. El cliente corre `medir_tls.py`, que ejecuta 1000 handshakes TLS y registra métricas desde los cgroups de Linux.
5. Los resultados se guardan en `resultados/<nombre_escenario>.csv`.
6. `analisis.py` lee todos los CSVs y genera las gráficas.

---

## Notas

- Los certificados en `certs/` son **autofirmados**, solo para uso en este laboratorio local. No son válidos para producción.
- El experimento fue diseñado y corrido en una sola máquina. Los tiempos pueden variar según el hardware del host.
- El protocolo negociado en todas las pruebas fue **TLSv1.3** con cipher suite `TLS_AES_256_GCM_SHA384`.
