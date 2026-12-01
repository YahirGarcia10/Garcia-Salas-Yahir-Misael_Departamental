
import os
import requests
import pandas as pd

MATRICULA = "PENDIENTE"
ARCHIVO_CSV = "data/samplesuperstore.csv"
MODELO = "qwen2.5:0.5b"
SALIDA = "necesidad_4_rag.csv"

df = pd.read_csv(ARCHIVO_CSV)

ventas = df["Sales"].sum()
ganancia = df["Profit"].sum()
margen = (ganancia / ventas) * 100

contexto = f"""
Información recuperada del conjunto de datos Superstore:
Ventas totales: ${ventas:,.2f}
Ganancia total: ${ganancia:,.2f}
Margen de ganancia: {margen:.2f}%
"""

pregunta = (
    "¿Cuáles son las ventas totales, la ganancia total y el margen "
    "de ganancia de la empresa? Explica brevemente."
)

esperada = (
    f"Ventas totales: ${ventas:,.2f}; "
    f"ganancia total: ${ganancia:,.2f}; "
    f"margen de ganancia: {margen:.2f}%."
)

prompt = f"""
Responde utilizando únicamente el contexto proporcionado.
Si algún dato no aparece, indícalo.

CONTEXTO:
{contexto}

PREGUNTA:
{pregunta}
"""

if os.path.exists(SALIDA):
    registros = pd.read_csv(SALIDA)
else:
    registros = pd.DataFrame(columns=[
        "matricula", "necesidad_id", "etapa", "iteracion",
        "prompt", "respuesta_esperada", "respuesta_obtenida",
        "acierto", "cambio_aplicado"
    ])

completadas = len(registros)

for i in range(completadas + 1, 11):
    print(f"\n===== N4 RAG - ITERACIÓN {i}/10 =====")

    try:
        respuesta = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": MODELO,
                "prompt": prompt,
                "stream": False,
                "options": {"temperature": 0.2}
            },
            timeout=180
        ).json()["response"]

    except Exception as e:
        respuesta = f"ERROR: {e}"

    print("\nRespuesta del modelo:")
    print(respuesta)

    while True:
        acierto = input(
            "\n¿La respuesta contiene correctamente los tres datos? (1=Sí, 0=No): "
        ).strip()
        if acierto in ["0", "1"]:
            break

    nuevo = {
        "matricula": MATRICULA,
        "necesidad_id": "N4",
        "etapa": "RAG",
        "iteracion": i,
        "prompt": prompt,
        "respuesta_esperada": esperada,
        "respuesta_obtenida": respuesta,
        "acierto": int(acierto),
        "cambio_aplicado": "Contexto recuperado con métricas calculadas desde el dataset"
    }

    registros = pd.concat(
        [registros, pd.DataFrame([nuevo])],
        ignore_index=True
    )
    registros.to_csv(SALIDA, index=False)

print("\nN4 RAG terminado. Archivo guardado:", SALIDA)
