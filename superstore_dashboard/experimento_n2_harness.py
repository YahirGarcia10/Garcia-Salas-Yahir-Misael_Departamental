
import pandas as pd
import requests
import os
import csv

# CONFIGURACIÓN
MATRICULA = "PENDIENTE"
ARCHIVO_CSV = "data/samplesuperstore.csv"
ARCHIVO_RESULTADOS = "necesidad_2_harness.csv"
MODELO = "qwen2.5:0.5b"

# HERRAMIENTA DE ANÁLISIS
def consultar_ganancias():
    df = pd.read_csv(ARCHIVO_CSV, encoding="latin1")
    ganancias = df.groupby("Region")["Profit"].sum().sort_values(ascending=False)
    return ganancias

# EJECUCIÓN DEL HARNESS
def ejecutar_experimento(iteracion):
    ganancias = consultar_ganancias()

    contexto = ganancias.to_string()
    region = ganancias.index[0]
    monto = ganancias.iloc[0]

    respuesta_esperada = f"{region} — ${monto:,.2f}"

    prompt = f"""
    Eres un asistente de análisis empresarial.
    Utiliza únicamente los datos proporcionados.
    No inventes información.

    DATOS RECUPERADOS:
    {contexto}

    PREGUNTA:
    ¿Qué región obtuvo la mayor ganancia?

    Responde con la región y el monto total.
    """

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

    print("\n====================================")
    print(f"N2 - HARNESS - ITERACIÓN {iteracion}")
    print("====================================")
    print("\nRespuesta esperada:")
    print(respuesta_esperada)
    print("\nRespuesta obtenida:")
    print(respuesta)

    while True:
        acierto = input("\n¿La respuesta es correcta? Escribe 1 o 0: ").strip()
        if acierto in ["0", "1"]:
            break
        print("Escribe únicamente 1 o 0.")

    return [
        MATRICULA, "N2", "Harness", iteracion,
        prompt, respuesta_esperada, respuesta,
        acierto, "Se integró un harness para coordinar datos, modelo y ejecución."
    ]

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
    resultado = ejecutar_experimento(i)

    with open(ARCHIVO_RESULTADOS, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(resultado)

print("\n¡N2 - HARNESS ha terminado!")
print(f"Resultados guardados en: {ARCHIVO_RESULTADOS}")
