import streamlit as st
import pandas as pd

# Configuración de la página
st.set_page_config(
    page_title="Dashboard de Ventas - Superstore",
    page_icon="📊",
    layout="wide"
)

st.markdown("""
<style>
    .stApp {
        background-color: #F3F6FB;
    }

    h1 {
        color: #12345A;
        font-weight: 800;
    }

    h2, h3 {
        color: #174A7E;
    }

    [data-testid="stSidebar"] {
        background-color: #E4ECF7;
    }

    [data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #D6E2F0;
        padding: 16px;
        border-radius: 12px;
        box-shadow: 0 2px 6px rgba(18, 52, 90, 0.07);
    }

    [data-testid="stMetricLabel"] {
        color: #456789;
    }

    [data-testid="stMetricValue"] {
        color: #12345A;
        font-weight: 700;
    }

    div[data-testid="stDataFrame"] {
        border: 1px solid #D6E2F0;
        border-radius: 10px;
    }
</style>
""", unsafe_allow_html=True)

# Cargar datos
df = pd.read_csv("data/samplesuperstore.csv")

# Convertir fechas
# Convertir fechas
df["Order Date"] = pd.to_datetime(df["Order Date"])
df["Ship Date"] = pd.to_datetime(df["Ship Date"])

# Crear columna del mes
df["Mes"] = df["Order Date"].dt.to_period("M").astype(str)

# Filtros del Dashboard
st.sidebar.header("🔎 Filtros")

regiones = ["Todas"] + sorted(df["Region"].dropna().unique().tolist())
categorias = ["Todas"] + sorted(df["Category"].dropna().unique().tolist())
años = ["Todos"] + sorted(df["Order Date"].dt.year.unique().tolist())

region_seleccionada = st.sidebar.selectbox(
    "Selecciona una región:",
    regiones
)

categoria_seleccionada = st.sidebar.selectbox(
    "Selecciona una categoría:",
    categorias
)

año_seleccionado = st.sidebar.selectbox(
    "Selecciona un año:",
    años
)

# Aplicar filtros
df_filtrado = df.copy()

if region_seleccionada != "Todas":
    df_filtrado = df_filtrado[
        df_filtrado["Region"] == region_seleccionada
    ]

if categoria_seleccionada != "Todas":
    df_filtrado = df_filtrado[
        df_filtrado["Category"] == categoria_seleccionada
    ]

if año_seleccionado != "Todos":
    df_filtrado = df_filtrado[
        df_filtrado["Order Date"].dt.year == año_seleccionado
    ]

# Título
st.title("📊 Dashboard de Ventas - Superstore")

st.write(
    "Análisis de ventas, ganancias, productos, categorías y regiones."
)

# Indicadores principales
st.subheader("Indicadores principales")

ventas_totales = df_filtrado["Sales"].sum()
ganancia_total = df_filtrado["Profit"].sum()
unidades_vendidas = df_filtrado["Quantity"].sum()
pedidos = df_filtrado["Order ID"].nunique()

# Nuevos indicadores
st.subheader("📌 Indicadores adicionales")

if ventas_totales != 0:
    margen_ganancia = (ganancia_total / ventas_totales) * 100
else:
    margen_ganancia = 0

if pedidos > 0:
    venta_promedio = ventas_totales / pedidos
else:
    venta_promedio = 0

if not df_filtrado.empty:
    descuento_promedio = df_filtrado["Discount"].mean() * 100
else:
    descuento_promedio = 0

col5, col6, col7 = st.columns(3)

with col5:
    st.metric(
        "📈 Margen de ganancia",
        f"{margen_ganancia:.2f}%"
    )

with col6:
    st.metric(
        "🧾 Venta promedio por pedido",
        f"${venta_promedio:,.2f}"
    )

with col7:
    st.metric(
        "🏷️ Descuento promedio",
        f"{descuento_promedio:.2f}%"
    )

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "💰 Ventas Totales",
        f"${ventas_totales:,.2f}"
    )

with col2:
    st.metric(
        "📈 Ganancia Total",
        f"${ganancia_total:,.2f}"
    )

with col3:
    st.metric(
        "📦 Unidades Vendidas",
        f"{unidades_vendidas:,}"
    )

with col4:
    st.metric(
        "🧾 Pedidos",
        f"{pedidos:,}"
    )

   # Ventas y ganancias por mes
st.subheader("📅 Ventas y ganancias por mes")

ventas_mes = (
    df_filtrado.groupby("Mes")[["Sales", "Profit"]]
    .sum()
    .reset_index()
)

st.line_chart(
    ventas_mes.set_index("Mes")
)

# Top 10 productos por ventas
st.subheader("🏆 Top 10 productos por ventas")

top_productos = (
    df_filtrado.groupby("Product Name")["Sales"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
    .sort_values(ascending=True)
)

st.bar_chart(top_productos)

# Ventas por categoría y subcategoría
st.subheader("🗂️ Ventas por categoría y subcategoría")

col1, col2 = st.columns(2)

with col1:
    ventas_categoria = (
        df_filtrado.groupby("Category")["Sales"]
        .sum()
        .sort_values(ascending=False)
    )

    st.bar_chart(ventas_categoria)

with col2:
    ventas_subcategoria = (
        df_filtrado.groupby("Sub-Category")["Sales"]
        .sum()
        .sort_values(ascending=False)
    )

    st.bar_chart(ventas_subcategoria)


# Región y descuento
st.subheader("🌎 Región y descuentos")

col1, col2 = st.columns(2)

with col1:
    ventas_region = (
        df_filtrado.groupby("Region")[["Sales", "Profit"]]
        .sum()
        .sort_values("Sales", ascending=False)
    )

    st.bar_chart(ventas_region)

with col2:
    descuento_ganancia = (
        df_filtrado.groupby("Discount")["Profit"]
        .sum()
        .reset_index()
        .sort_values("Discount")
    )

    st.line_chart(
        descuento_ganancia.set_index("Discount")
    )


# Tabla de datos filtrados

# Conclusiones automáticas
st.subheader("💡 Conclusiones del análisis")

if df_filtrado.empty:
    st.warning(
        "No hay datos para generar conclusiones. "
        "Cambia los filtros seleccionados."
    )

else:
    # Categoría con mayores ventas
    ventas_categoria_insight = (
        df_filtrado.groupby("Category")["Sales"].sum()
    )
    mejor_categoria = ventas_categoria_insight.idxmax()
    ventas_mejor_categoria = ventas_categoria_insight.max()

    # Producto con mayores ventas
    ventas_producto_insight = (
        df_filtrado.groupby("Product Name")["Sales"].sum()
    )
    mejor_producto = ventas_producto_insight.idxmax()
    ventas_mejor_producto = ventas_producto_insight.max()

    # Región con mayores ganancias
    ganancias_region_insight = (
        df_filtrado.groupby("Region")["Profit"].sum()
    )
    mejor_region = ganancias_region_insight.idxmax()
    ganancias_mejor_region = ganancias_region_insight.max()

    # Presentar los hallazgos
    st.markdown(
        f"""
        <div style="
            background-color: #FFFFFF;
            border-left: 5px solid #2563A6;
            padding: 16px 20px;
            border-radius: 10px;
            margin-bottom: 12px;
        ">
            <h4 style="color: #12345A; margin-top: 0;">
                🗂️ Categoría destacada
            </h4>
            <p style="color: #334155; margin-bottom: 0;">
                La categoría con mayores ventas es
                <b>{mejor_categoria}</b>, con un total de
                <b>${ventas_mejor_categoria:,.2f}</b>.
            </p>
        </div>

        <div style="
            background-color: #FFFFFF;
            border-left: 5px solid #2563A6;
            padding: 16px 20px;
            border-radius: 10px;
            margin-bottom: 12px;
        ">
            <h4 style="color: #12345A; margin-top: 0;">
                🏆 Producto destacado
            </h4>
            <p style="color: #334155; margin-bottom: 0;">
                El producto con mayores ventas es
                <b>{mejor_producto}</b>, con
                <b>${ventas_mejor_producto:,.2f}</b> acumulados.
            </p>
        </div>

        <div style="
            background-color: #FFFFFF;
            border-left: 5px solid #2563A6;
            padding: 16px 20px;
            border-radius: 10px;
            margin-bottom: 12px;
        ">
            <h4 style="color: #12345A; margin-top: 0;">
                🌎 Región destacada
            </h4>
            <p style="color: #334155; margin-bottom: 0;">
                La región con mayores ganancias totales es
                <b>{mejor_region}</b>, con
                <b>${ganancias_mejor_region:,.2f}</b>.
            </p>
        </div>

        <div style="
            background-color: #E4ECF7;
            padding: 16px 20px;
            border-radius: 10px;
            margin-top: 16px;
        ">
            <h4 style="color: #12345A; margin-top: 0;">
                📊 Resumen general
            </h4>
            <p style="color: #334155; margin-bottom: 0;">
                En la selección actual se registran
                <b>{pedidos:,} pedidos</b>, ventas por
                <b>${ventas_totales:,.2f}</b> y ganancias por
                <b>${ganancia_total:,.2f}</b>.
                El margen de ganancia calculado es
                <b>{margen_ganancia:.2f}%</b>.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )
st.subheader("📋 Datos filtrados")

st.dataframe(df_filtrado)


# ==========================================
# ANALISIS INTELIGENTE CON IA LOCAL (OLLAMA)
# ==========================================

import json
import urllib.request

st.divider()
st.subheader("🤖 Análisis inteligente con IA")
st.write(
    "Consulta a la inteligencia artificial para obtener "
    "una interpretación de los resultados del dashboard."
)

st.info(
    "La IA analizará los datos correspondientes a los filtros "
    "que tengas seleccionados."
)

if df_filtrado.empty:

    st.warning(
        "No hay datos disponibles para realizar el análisis. "
        "Modifica los filtros."
    )

else:

    if st.button("✨ Generar análisis con IA", type="primary"):

        # Preparar los datos calculados por Python
        datos_analisis = {
            "ventas_totales": round(float(ventas_totales), 2),
            "ganancia_total": round(float(ganancia_total), 2),
            "unidades_vendidas": int(unidades_vendidas),
            "pedidos": int(pedidos),
            "margen_ganancia": round(float(margen_ganancia), 2),
            "descuento_promedio": round(float(descuento_promedio), 2),

            "top_5_productos": {
                str(nombre): round(float(venta), 2)
                for nombre, venta in
                top_productos.sort_values(
                    ascending=False
                ).head(5).items()
            },

            "ventas_por_categoria": {
                str(nombre): round(float(venta), 2)
                for nombre, venta in ventas_categoria.items()
            },

            "ventas_y_ganancias_por_region": {
                str(region): {
                    "ventas": round(float(valores["Sales"]), 2),
                    "ganancias": round(float(valores["Profit"]), 2)
                }
                for region, valores in ventas_region.iterrows()
            }
        }

        # Instrucciones para el modelo
        prompt = f"""
        Actúa como un analista profesional de datos comerciales.

        Analiza la siguiente información del dashboard Superstore:

        {json.dumps(datos_analisis, ensure_ascii=False, indent=2)}

        INSTRUCCIONES IMPORTANTES:

        1. Responde exclusivamente en español.
        2. Analiza las ventas y ganancias.
        3. Identifica los productos más importantes.
        4. Compara el desempeño de las regiones.
        5. Explica el comportamiento de las categorías.
        6. Menciona oportunidades de mejora para el negocio.
        7. Utiliza exclusivamente las cifras proporcionadas.
        8. No inventes datos, porcentajes, comparaciones
           históricas ni causas que no estén respaldadas.
        9. Si un dato no está disponible, indícalo.
        10. Organiza tu respuesta con títulos y conclusiones.

        Genera un análisis claro, útil y profesional.
        """

        # Conectar con Ollama
        solicitud = {
            "model": "qwen2.5:0.5b",
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.2
            }
        }

        try:

            with st.spinner(
                "La IA está analizando los datos. "
                "Esto puede tardar unos momentos..."
            ):

                peticion = urllib.request.Request(
                    "http://localhost:11434/api/generate",
                    data=json.dumps(solicitud).encode("utf-8"),
                    headers={
                        "Content-Type": "application/json"
                    }
                )

                with urllib.request.urlopen(
                    peticion,
                    timeout=180
                ) as respuesta:

                    resultado = json.loads(
                        respuesta.read().decode("utf-8")
                    )

            st.success("¡Análisis generado correctamente!")

            st.markdown("### 📊 Resultados del análisis")

            st.markdown(resultado["response"])

            st.caption(
                "Análisis generado localmente mediante "
                "Ollama y Qwen 2.5."
            )

        except Exception as error:

            st.error(
                "No fue posible generar el análisis. "
                "Verifica que Ollama esté funcionando."
            )

            st.code(str(error))
