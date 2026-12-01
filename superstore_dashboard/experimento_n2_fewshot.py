
import pandas as pd
import requests
import os
import csv

# CONFIGURACIÓN
MATRICULA = "PENDIENTE"
ARCHIVO_CSV = "data/samplesuperstore.csv"
ARCHIVO_RESULTADOS = "necesidad_2_fewshot.csv"
MODELO = "qwen2.5:0.5b"

# CARGAR DATOS
df = pd.read_csv(ARCHIVO_CSV, encoding="latin1")

# CALCULAR GANANCIAS POR REGIÓN
ganancias = df.groupby("Region")["Profit"].sum().sort_values(ascending=False)

region_correcta = ganancias.index[0]
ganancia_correcta = ganancias.iloc[0]

respuesta_esperada = f"{region_correcta} — ${ganancia_correcta:,.2f}"

# EJEMPLOS FEW-SHOT
ejemplos = """
Ejemplo 1:
Pregunta: ¿Qué región tiene las menores ganancias?
Respuesta: Nombre de la región — monto total.

Ejemplo 2:
Pregunta: ¿Cómo se debe responder una consulta de ganancias?
Respuesta: Indicando la región y la cantidad total en dólares.
"""

# PROMPT
prompt = f"""
Eres un asistente que analiza datos empresariales.
Utiliza exclusivamente los datos proporcionados.
No inventes cantidades ni regiones.

Ejemplos de respuesta:
{ejemplos}

Datos de ganancias por región:
{ganancias.to_string()}

Pregunta:
¿Qué región obtuvo la mayor ganancia?

Responde únicamente con el nombre de la región
y el monto total de ganancias.
"""

# CREAR ARCHIVO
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
    print(f"NECESIDAD N2 - FEW-SHOT - ITERACIÓN {i}")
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

    with open(ARCHIVO_RESULTADOS, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            MATRICULA, "N2", "Few-shot", i,
            prompt, respuesta_esperada, respuesta,
            acierto, "Se agregaron ejemplos al prompt (few-shot)."
        ])

print("\n¡N2 - FEW-SHOT ha terminado!")
print(f"Resultados guardados en: {ARCHIVO_RESULTADOS}")
