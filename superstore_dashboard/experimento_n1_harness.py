
import pandas as pd
import requests
import os
import csv

# CONFIGURACIÓN
MATRICULA = "PENDIENTE"
ARCHIVO_CSV = "data/samplesuperstore.csv"
ARCHIVO_RESULTADOS = "necesidad_1_harness.csv"
MODELO = "qwen2.5:0.5b"

# HERRAMIENTA: análisis de datos con Pandas
def consultar_ventas_categoria():
    df = pd.read_csv(ARCHIVO_CSV, encoding="latin1")
    ventas = df.groupby("Category")["Sales"].sum().sort_values(ascending=False)
    return ventas

# EJECUCIÓN DEL HARNESS
def ejecutar_experimento(iteracion):
    ventas = consultar_ventas_categoria()

    contexto = ventas.to_string()
    categoria = ventas.index[0]
    monto = ventas.iloc[0]

    respuesta_esperada = f"{categoria} — ${monto:,.2f}"

    prompt = f"""
    Eres un asistente de análisis empresarial.
    Utiliza únicamente los datos proporcionados.
    No inventes información.

    DATOS:
    {contexto}

    PREGUNTA:
    ¿Qué categoría generó las mayores ventas?

    Responde con la categoría y el monto total.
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
    print(f"N1 - HARNESS - ITERACIÓN {iteracion}")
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
        MATRICULA, "N1", "Harness", iteracion,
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

print("\n¡N1 - HARNESS ha terminado!")
print(f"Resultados guardados en: {ARCHIVO_RESULTADOS}")
