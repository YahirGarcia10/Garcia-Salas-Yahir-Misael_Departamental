
import csv
import json
import os
import urllib.request

import pandas as pd

# ==========================================
# EXPERIMENTO N1 - ETAPA INICIAL
# ==========================================

ARCHIVO_CSV = "data/samplesuperstore.csv"
ARCHIVO_RESULTADOS = "necesidad_1.csv"

MATRICULA = "PENDIENTE"

MODELO = "qwen2.5:0.5b"
TEMPERATURA = 0.2

PREGUNTA = (
    "¿Qué categoría registra el mayor total de ventas? "
    "Indica el nombre de la categoría y el monto total."
)

RESPUESTA_ESPERADA = (
    "Technology — $839,893.28"
)

COLUMNAS = [
    "matricula",
    "necesidad_id",
    "etapa",
    "iteracion",
    "prompt",
    "respuesta_esperada",
    "respuesta_obtenida",
    "acierto",
    "cambio_aplicado"
]

# 1. Leer el dataset y calcular ventas por categoría
df = pd.read_csv(ARCHIVO_CSV)

ventas_categoria = (
    df.groupby("Category")["Sales"]
    .sum()
    .sort_values(ascending=False)
)

contexto = "\n".join(
    f"{categoria}: ${ventas:,.2f}"
    for categoria, ventas in ventas_categoria.items()
)

# 2. Prompt de la etapa inicial
prompt = f"""
Actúa como un analista de datos comerciales.

Utiliza únicamente la información proporcionada.

Información de ventas por categoría:
{contexto}

Pregunta:
{PREGUNTA}

Responde en español, de forma breve.
Indica la categoría y su total de ventas.
No inventes cifras ni información adicional.
"""

# 3. Revisar cuántas iteraciones iniciales ya existen
iteraciones_existentes = 0

if os.path.exists(ARCHIVO_RESULTADOS):
    with open(
        ARCHIVO_RESULTADOS,
        "r",
        encoding="utf-8",
        newline=""
    ) as archivo:

        lector = csv.DictReader(archivo)

        for fila in lector:
            if (
                fila["necesidad_id"] == "N1"
                and fila["etapa"] == "inicial"
            ):
                iteraciones_existentes += 1

if iteraciones_existentes >= 10:
    print("N1 inicial ya tiene 10 iteraciones.")
    raise SystemExit

# 4. Realizar las iteraciones restantes
for iteracion in range(
    iteraciones_existentes + 1,
    11
):

    print("\n" + "=" * 45)
    print(f"NECESIDAD N1 - ITERACIÓN {iteracion}")
    print("=" * 45)

    print("\nRespuesta esperada:")
    print(RESPUESTA_ESPERADA)

    solicitud = {
        "model": MODELO,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": TEMPERATURA
        }
    }

    try:
        peticion = urllib.request.Request(
            "http://localhost:11434/api/generate",
            data=json.dumps(
                solicitud
            ).encode("utf-8"),
            headers={
                "Content-Type": "application/json"
            }
        )

        with urllib.request.urlopen(
            peticion,
            timeout=180
        ) as respuesta:

            resultado = json.loads(
                respuesta.read().decode("utf-8")
            )

        respuesta_modelo = resultado["response"]

        print("\nRespuesta obtenida:")
        print(respuesta_modelo)

        # Evaluación manual de la respuesta
        while True:
            acierto = input(
                "\n¿La respuesta es correcta? "
                "Escribe 1 o 0: "
            ).strip()

            if acierto in ["1", "0"]:
                break

            print("Escribe solamente 1 o 0.")

        fila = {
            "matricula": MATRICULA,
            "necesidad_id": "N1",
            "etapa": "inicial",
            "iteracion": iteracion,
            "prompt": prompt,
            "respuesta_esperada": RESPUESTA_ESPERADA,
            "respuesta_obtenida": respuesta_modelo,
            "acierto": acierto,
            "cambio_aplicado": "sin cambios"
        }

        # Guardar cada iteración inmediatamente
        existe_archivo = os.path.exists(
            ARCHIVO_RESULTADOS
        )

        with open(
            ARCHIVO_RESULTADOS,
            "a",
            encoding="utf-8",
            newline=""
        ) as archivo:

            escritor = csv.DictWriter(
                archivo,
                fieldnames=COLUMNAS
            )

            if not existe_archivo:
                escritor.writeheader()

            escritor.writerow(fila)

        print(
            f"Iteración {iteracion} guardada."
        )

    except Exception as error:
        print("\nError durante la iteración:")
        print(error)
        break

print("\nExperimento N1 inicial terminado.")
