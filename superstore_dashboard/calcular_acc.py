
import pandas as pd
import os

archivos = {
    "N1": ["necesidad_1.csv", "necesidad_1_fewshot.csv", "necesidad_1_rag.csv", "necesidad_1_harness.csv"],
    "N2": ["necesidad_2.csv", "necesidad_2_fewshot.csv", "necesidad_2_rag.csv", "necesidad_2_harness.csv"],
    "N3": ["necesidad_3.csv", "necesidad_3_fewshot.csv", "necesidad_3_rag.csv", "necesidad_3_harness.csv"],
    "N4": ["necesidad_4.csv", "necesidad_4_fewshot.csv", "necesidad_4_rag.csv", "necesidad_4_harness.csv"],
    "N5": ["necesidad_5.csv", "necesidad_5_fewshot.csv", "necesidad_5_rag.csv", "necesidad_5_harness.csv"]
}

etapas = ["Inicial", "Few-shot", "RAG", "Harness"]

resultados = []

for necesidad, lista_archivos in archivos.items():
    for etapa, archivo in zip(etapas, lista_archivos):
        df = pd.read_csv(archivo)

        aciertos = pd.to_numeric(df["acierto"], errors="coerce").fillna(0).sum()
        total = len(df)

        acc = (aciertos / total) * 100 if total else 0

        resultados.append({
            "Necesidad": necesidad,
            "Etapa": etapa,
            "Aciertos": int(aciertos),
            "Total": total,
            "ACC (%)": round(acc, 2)
        })

tabla = pd.DataFrame(resultados)

print("\n===== RESULTADOS ACC =====\n")
print(tabla.to_string(index=False))

tabla.to_csv("resultados_acc.csv", index=False)

print("\nArchivo guardado: resultados_acc.csv")
