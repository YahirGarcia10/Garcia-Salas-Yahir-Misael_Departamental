
import pandas as pd
import requests
import os
import csv

# CONFIGURACIÓN
MATRICULA = "PENDIENTE"
ARCHIVO_CSV = "data/samplesuperstore.csv"
ARCHIVO_RESULTADOS = "necesidad_1_rag.csv"
MODELO = "qwen2.5:0.5b"

# Cargar el conjunto de datos
df = pd.read_csv(ARCHIVO_CSV, encoding="latin1")

# Recuperación de información: calcular ventas por categoría
ventas = (
    df.groupby("Category")["Sales"]
    .sum()
    .sort_values(ascending=False)
)

# Contexto recuperado
contexto = ventas.to_string()

categoria_correcta = ventas.index[0]
venta_correcta = ventas.iloc[0]

respuesta_esperada = (
    f"{categoria_correcta} — ${venta_correcta:,.2f}"
)

# Prompt con información recuperada
prompt = f"""
Eres un asistente que analiza información empresarial.

Utiliza exclusivamente el contexto recuperado.
No inventes categorías ni cantidades.
Identifica la categoría con mayores ventas.

CONTEXTO RECUPERADO DEL CSV:
{contexto}

PREGUNTA:
¿Qué categoría generó las mayores ventas?

Responde únicamente con el nombre de la categoría
y el monto total de ventas.
"""

# Crear archivo de resultados si no existe
if not os.path.exists(ARCHIVO_RESULTADOS):
    with open(ARCHIVO_RESULTADOS, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "matricula", "necesidad_id", "etapa", "iteracion",
            "prompt", "respuesta_esperada", "respuesta_obtenida",
            "acierto", "cambio_aplicado"
        ])

# Identificar iteraciones ya realizadas
registros = pd.read_csv(ARCHIVO_RESULTADOS)
completadas = len(registros)

for i in range(completadas + 1, 11):

    print("\n====================================")
    print(f"NECESIDAD N1 - RAG - ITERACIÓN {i}")
    print("====================================")

    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": MODELO,
                "prompt": prompt,
                "stream": False,
                "options": {"temperature": 0.2}
            },
            timeout=180
        )

        response.raise_for_status()
        respuesta = response.json()["response"].strip()

    except Exception as e:
        respuesta = f"ERROR: {e}"

    print("\nRespuesta esperada:")
    print(respuesta_esperada)

    print("\nRespuesta obtenida:")
    print(respuesta)

    while True:
        acierto = input(
            "\n¿La respuesta es correcta? Escribe 1 o 0: "
        ).strip()

        if acierto in ["0", "1"]:
            break

        print("Escribe únicamente 1 o 0.")

    cambio = "Se incorporó contexto recuperado del CSV mediante Pandas (RAG)."

    with open(ARCHIVO_RESULTADOS, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            MATRICULA, "N1", "RAG", i,
            prompt, respuesta_esperada, respuesta,
            acierto, cambio
        ])

print("\n¡Las 10 iteraciones de N1 - RAG han terminado!")
print(f"Resultados guardados en: {ARCHIVO_RESULTADOS}")
