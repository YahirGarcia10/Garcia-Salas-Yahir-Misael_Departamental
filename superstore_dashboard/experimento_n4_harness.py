
import os
import requests
import pandas as pd

MATRICULA = "PENDIENTE"
ARCHIVO_CSV = "data/samplesuperstore.csv"
MODELO = "qwen2.5:0.5b"
SALIDA = "necesidad_4_harness.csv"

df = pd.read_csv(ARCHIVO_CSV)

ventas = df["Sales"].sum()
ganancia = df["Profit"].sum()
margen = (ganancia / ventas) * 100

def calcular_metricas(datos):
    return {
        "ventas": datos["Sales"].sum(),
        "ganancia": datos["Profit"].sum(),
        "margen": (datos["Profit"].sum() / datos["Sales"].sum()) * 100
    }

def generar_respuesta(metricas):
    contexto = f"""
    Ventas totales: ${metricas['ventas']:,.2f}
    Ganancia total: ${metricas['ganancia']:,.2f}
    Margen de ganancia: {metricas['margen']:.2f}%
    """

    prompt = f"""
    Utiliza los siguientes resultados para responder.
    Explica brevemente las tres métricas.

    {contexto}
    """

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

    return prompt, respuesta

esperada = (
    f"Ventas totales: ${ventas:,.2f}; "
    f"ganancia total: ${ganancia:,.2f}; "
    f"margen de ganancia: {margen:.2f}%."
)

columnas = [
    "matricula", "necesidad_id", "etapa", "iteracion",
    "prompt", "respuesta_esperada", "respuesta_obtenida",
    "acierto", "cambio_aplicado"
]

if os.path.exists(SALIDA):
    registros = pd.read_csv(SALIDA)
else:
    registros = pd.DataFrame(columns=columnas)

completadas = len(registros)

for i in range(completadas + 1, 11):
    print(f"\n===== N4 HARNESS - ITERACIÓN {i}/10 =====")

    try:
        metricas = calcular_metricas(df)
        prompt, respuesta = generar_respuesta(metricas)
    except Exception as e:
        prompt = "Cálculo de métricas y generación de respuesta mediante Harness."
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
        "etapa": "Harness",
        "iteracion": i,
        "prompt": prompt,
        "respuesta_esperada": esperada,
        "respuesta_obtenida": respuesta,
        "acierto": int(acierto),
        "cambio_aplicado": "Flujo automatizado de cálculo, generación y registro de resultados"
    }

    registros = pd.concat(
        [registros, pd.DataFrame([nuevo])],
        ignore_index=True
    )
    registros.to_csv(SALIDA, index=False)

print("\nN4 Harness terminado. Archivo guardado:", SALIDA)
