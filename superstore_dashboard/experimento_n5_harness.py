
import os
import requests
import pandas as pd

MATRICULA = "PENDIENTE"
ARCHIVO_CSV = "data/samplesuperstore.csv"
MODELO = "qwen2.5:0.5b"
SALIDA = "necesidad_5_harness.csv"

df = pd.read_csv(ARCHIVO_CSV)

def analizar_dataset(datos):
    ganancias = datos.groupby("Sub-Category")["Profit"].sum()
    subcategoria = ganancias.idxmin()
    menor_ganancia = ganancias.min()

    return {
        "subcategoria": subcategoria,
        "ganancia": menor_ganancia
    }

def generar_respuesta(resultado):
    contexto = f"""
    Subcategoría con menor ganancia: {resultado['subcategoria']}
    Ganancia: ${resultado['ganancia']:,.2f}
    """

    prompt = f"""
    Analiza la información proporcionada y responde:
    ¿Qué subcategoría de productos generó la menor ganancia?

    Indica el nombre y el monto correspondiente.
    
    CONTEXTO:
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
    )

    respuesta.raise_for_status()
    return prompt, respuesta.json()["response"]

resultado = analizar_dataset(df)
esperada = (
    f"{resultado['subcategoria']} — "
    f"${resultado['ganancia']:,.2f}"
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
    print(f"\n===== N5 HARNESS - ITERACIÓN {i}/10 =====")

    try:
        prompt, respuesta = generar_respuesta(resultado)
    except Exception as e:
        prompt = "Análisis del dataset y generación automatizada de respuesta."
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
        "etapa": "Harness",
        "iteracion": i,
        "prompt": prompt,
        "respuesta_esperada": esperada,
        "respuesta_obtenida": respuesta,
        "acierto": int(acierto),
        "cambio_aplicado": "Flujo automatizado de análisis, generación y registro de resultados"
    }

    registros = pd.concat(
        [registros, pd.DataFrame([nuevo])],
        ignore_index=True
    )
    registros.to_csv(SALIDA, index=False)

print("\n¡N5 HARNESS TERMINADO!")
print("Archivo guardado:", SALIDA)
