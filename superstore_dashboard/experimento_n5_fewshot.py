
import os
import requests
import pandas as pd

MATRICULA = "PENDIENTE"
ARCHIVO_CSV = "data/samplesuperstore.csv"
MODELO = "qwen2.5:0.5b"
SALIDA = "necesidad_5_fewshot.csv"

df = pd.read_csv(ARCHIVO_CSV)

ganancias = df.groupby("Sub-Category")["Profit"].sum()
subcategoria = ganancias.idxmin()
menor_ganancia = ganancias.min()

esperada = f"{subcategoria} — ${menor_ganancia:,.2f}"

prompt = f"""
Eres un asistente que analiza datos de ventas.

Ejemplos:

Pregunta: ¿Qué subcategoría tiene la mayor ganancia?
Respuesta: Copiers.

Pregunta: ¿Qué subcategoría tiene la menor cantidad de unidades vendidas?
Respuesta: Fasteners.

Ahora responde:

Pregunta: ¿Qué subcategoría de productos generó la menor ganancia?
Indica el nombre de la subcategoría y el monto correspondiente.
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
    print(f"\n===== N5 FEW-SHOT - ITERACIÓN {i}/10 =====")

    try:
        resultado = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": MODELO,
                "prompt": prompt,
                "stream": False,
                "options": {"temperature": 0.2}
            },
            timeout=180
        )
        resultado.raise_for_status()
        respuesta = resultado.json()["response"]
    except Exception as e:
        respuesta = f"ERROR: {e}"

    print("\nRespuesta del modelo:")
    print(respuesta)

    while True:
        acierto = input(
            "\n¿La respuesta identifica Tables y su ganancia de -$17,753.21? (1=Sí, 0=No): "
        ).strip()
        if acierto in ["0", "1"]:
            break

    nuevo = {
        "matricula": MATRICULA,
        "necesidad_id": "N5",
        "etapa": "Few-shot",
        "iteracion": i,
        "prompt": prompt,
        "respuesta_esperada": esperada,
        "respuesta_obtenida": respuesta,
        "acierto": int(acierto),
        "cambio_aplicado": "Incorporación de ejemplos de referencia al prompt"
    }

    registros = pd.concat(
        [registros, pd.DataFrame([nuevo])],
        ignore_index=True
    )
    registros.to_csv(SALIDA, index=False)

print("\nN5 Few-shot terminado. Archivo guardado:", SALIDA)
