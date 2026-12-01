
import pandas as pd
import requests
import os
import csv

# CONFIGURACIÓN
MATRICULA = "PENDIENTE"
ARCHIVO_CSV = "data/samplesuperstore.csv"
ARCHIVO_RESULTADOS = "necesidad_4.csv"
MODELO = "qwen2.5:0.5b"

# CARGAR DATOS
df = pd.read_csv(ARCHIVO_CSV, encoding="latin1")

# CALCULAR INDICADORES
ventas = df["Sales"].sum()
ganancias = df["Profit"].sum()
margen = (ganancias / ventas) * 100

respuesta_esperada = (
    f"Ventas: ${ventas:,.2f} | "
    f"Ganancias: ${ganancias:,.2f} | "
    f"Margen: {margen:.2f}%"
)

# PROMPT INICIAL
prompt = f"""
Eres un asistente especializado en análisis empresarial.

Datos generales de la empresa:
Total de ventas: ${ventas:,.2f}
Total de ganancias: ${ganancias:,.2f}
Margen de ganancia: {margen:.2f}%

Pregunta:
¿Cuál es el total de ventas, ganancias y margen de ganancia
de la empresa?

Responde indicando los tres indicadores.
No inventes información.
"""

# CREAR ARCHIVO DE RESULTADOS
if not os.path.exists(ARCHIVO_RESULTADOS):
    with open(ARCHIVO_RESULTADOS, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "matricula", "necesidad_id", "etapa", "iteracion",
            "prompt", "respuesta_esperada", "respuesta_obtenida",
            "acierto", "cambio_aplicado"
        ])

# CONTINUAR DESDE LA ÚLTIMA ITERACIÓN
registros = pd.read_csv(ARCHIVO_RESULTADOS)
completadas = len(registros)

for i in range(completadas + 1, 11):

    print("\n====================================")
    print(f"NECESIDAD N4 - INICIAL - ITERACIÓN {i}")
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

    with open(ARCHIVO_RESULTADOS, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            MATRICULA, "N4", "Inicial", i,
            prompt, respuesta_esperada, respuesta,
            acierto, "Sin cambios; etapa inicial."
        ])

print("\n¡N4 - INICIAL ha terminado!")
print(f"Resultados guardados en: {ARCHIVO_RESULTADOS}")
