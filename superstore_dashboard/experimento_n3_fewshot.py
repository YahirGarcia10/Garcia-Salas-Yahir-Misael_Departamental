
import pandas as pd
import requests
import os
import csv

# CONFIGURACIÓN
MATRICULA = "PENDIENTE"
ARCHIVO_CSV = "data/samplesuperstore.csv"
ARCHIVO_RESULTADOS = "necesidad_3_fewshot.csv"
MODELO = "qwen2.5:0.5b"

# CARGAR DATOS
df = pd.read_csv(ARCHIVO_CSV, encoding="latin1")

# CALCULAR VENTAS POR PRODUCTO
ventas = (
    df.groupby("Product Name")["Sales"]
    .sum()
    .sort_values(ascending=False)
)

producto_correcto = ventas.index[0]
venta_correcta = ventas.iloc[0]

respuesta_esperada = f"{producto_correcto} — ${venta_correcta:,.2f}"

# EJEMPLOS FEW-SHOT
ejemplos = """
Ejemplo 1:
Pregunta: ¿Qué producto tiene las menores ventas?
Respuesta: Nombre del producto — monto total en dólares.

Ejemplo 2:
Pregunta: ¿Cómo se debe responder una consulta de ventas?
Respuesta: Indicando el nombre completo del producto y su monto total.
"""

# PROMPT FEW-SHOT
prompt = f"""
Eres un asistente especializado en análisis de datos empresariales.

Utiliza exclusivamente los datos proporcionados.
No inventes nombres ni cantidades.

Ejemplos:
{ejemplos}

Datos de ventas por producto:
{ventas.head(20).to_string()}

Pregunta:
¿Qué producto generó las mayores ventas?

Responde únicamente con el nombre del producto
y el monto total de ventas.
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
    print(f"NECESIDAD N3 - FEW-SHOT - ITERACIÓN {i}")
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
            MATRICULA, "N3", "Few-shot", i,
            prompt, respuesta_esperada, respuesta,
            acierto, "Se agregaron ejemplos al prompt (few-shot)."
        ])

print("\n¡N3 - FEW-SHOT ha terminado!")
print(f"Resultados guardados en: {ARCHIVO_RESULTADOS}")
