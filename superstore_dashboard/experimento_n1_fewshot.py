
import pandas as pd
import requests
import json
import os
import csv

# CONFIGURACIÓN
MATRICULA = "PENDIENTE"
ARCHIVO_CSV = "data/samplesuperstore.csv"
ARCHIVO_RESULTADOS = "necesidad_1_fewshot.csv"
MODELO = "qwen2.5:0.5b"

# Cargar datos y calcular ventas por categoría
df = pd.read_csv(ARCHIVO_CSV, encoding="latin1")
ventas = df.groupby("Category")["Sales"].sum().sort_values(ascending=False)

categoria_correcta = ventas.index[0]
venta_correcta = ventas.iloc[0]

respuesta_esperada = f"{categoria_correcta} — ${venta_correcta:,.2f}"

# Ejemplos para orientar el formato de respuesta
ejemplos = """
Ejemplo 1:
Pregunta: ¿Qué categoría tiene las menores ventas?
Respuesta: Furniture — $X.XX

Ejemplo 2:
Pregunta: ¿Qué información debe incluir una respuesta de ventas?
Respuesta: Nombre de la categoría y monto total en dólares.
"""

prompt = f"""
Eres un asistente que analiza datos de ventas de una empresa.

Utiliza únicamente los datos proporcionados.
No inventes cantidades ni categorías.
Responde con el nombre de la categoría y el monto total.

Ejemplos de formato:
{ejemplos}

Datos de ventas por categoría:
{ventas.to_string()}

Pregunta:
¿Qué categoría generó las mayores ventas?

Responde únicamente con la categoría y su monto total.
"""

# Crear archivo si no existe
if not os.path.exists(ARCHIVO_RESULTADOS):
    with open(ARCHIVO_RESULTADOS, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "matricula", "necesidad_id", "etapa", "iteracion",
            "prompt", "respuesta_esperada", "respuesta_obtenida",
            "acierto", "cambio_aplicado"
        ])

# Consultar iteraciones ya registradas
if os.path.exists(ARCHIVO_RESULTADOS):
    registros = pd.read_csv(ARCHIVO_RESULTADOS)
    completadas = len(registros)
else:
    completadas = 0

for i in range(completadas + 1, 11):
    print("\n====================================")
    print(f"NECESIDAD N1 - FEW-SHOT - ITERACIÓN {i}")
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
        acierto = input("\n¿La respuesta es correcta? Escribe 1 o 0: ").strip()
        if acierto in ["0", "1"]:
            break
        print("Escribe únicamente 1 o 0.")

    cambio = "Se agregaron ejemplos al prompt (few-shot)."

    with open(ARCHIVO_RESULTADOS, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            MATRICULA, "N1", "few-shot", i,
            prompt, respuesta_esperada, respuesta,
            acierto, cambio
        ])

print("\n¡Las 10 iteraciones de N1 - Few-shot han terminado!")
print(f"Resultados guardados en: {ARCHIVO_RESULTADOS}")
