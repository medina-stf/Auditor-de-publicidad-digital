import streamlit as st
import pandas as pd
import plotly.express as px

# Configuración de la página
st.set_page_config(page_title="Dashboard de Publicidad Digital", page_icon="📊", layout="wide")

st.title("Auditor de Rentabilidad: Publicidad Digital")
st.markdown("Monitoreo de inversión publicitaria y retorno de flujo de caja.")
st.divider()

# Carga de datos
st.sidebar.header("⚙️ Configuración")
archivo_subido = st.sidebar.file_uploader("Sube tu reporte (CSV o Excel)", type=["csv", "xlsx", "xls"])

if archivo_subido is None:
    st.info("¡Bienvenido al Auditor Financiero! Sube tu reporte (CSV o Excel) en el menú lateral para generar tus métricas automáticas.")
    st.stop()

# Lectura adaptativa (CSV o Excel)
if archivo_subido.name.endswith('.csv'):
    df = pd.read_csv(archivo_subido)
else:
    df = pd.read_excel(archivo_subido)

# Traductor automático de columnas
# Se limpian los nombres
df.columns = df.columns.str.strip().str.lower()

# Diccionario de sinónimos (mapea lo que sube el usuario a lo que el código necesita)
mapeo_columnas = {
    "fecha": "Fecha", 
    "date": "Fecha", 
    "día": "Fecha",
    "dia": "Fecha",
    
    "inversion_usd": "Inversion_USD",
    "inversion": "Inversion_USD", 
    "gasto": "Inversion_USD", 
    "spend": "Inversion_USD",
    "costo": "Inversion_USD",
    "importe gastado (usd)": "Inversion_USD",
    "importe gastado (mxn)": "Inversion_USD",
    "importe gastado": "Inversion_USD",
    
    "ingresos_usd": "Ingresos_USD",
    "ingresos": "Ingresos_USD", 
    "revenue": "Ingresos_USD", 
    "valor de conversión": "Ingresos_USD",
    "valor de conversion": "Ingresos_USD",
    
    "ventas_realizadas": "Ventas_Realizadas",
    "ventas": "Ventas_Realizadas", 
    "sales": "Ventas_Realizadas",
    "compras": "Ventas_Realizadas",
    "resultados": "Ventas_Realizadas"
}

# Renombramiento de las columnas usando el diccionario
df = df.rename(columns=mapeo_columnas)

# Validación de datos
columnas_requeridas = ["Fecha", "Inversion_USD", "Ingresos_USD", "Ventas_Realizadas"]
if not all(col in df.columns for col in columnas_requeridas):
    faltantes = [col for col in columnas_requeridas if col not in df.columns]
    st.error("❌ Error de Formato: Faltan datos clave en tu archivo.")
    st.warning(f"El sistema no pudo identificar las siguientes métricas: {', '.join(faltantes)}")
    st.info(f"Columnas detectadas en tu archivo (después de intentar traducirlas): {', '.join(df.columns)}")
    st.stop() # Frena la app para que no salga el temido error rojo de Python

# Si pasa la validación, se sigue con las fechas
df["Fecha"] = pd.to_datetime(df["Fecha"])

# Filtros de fechas
st.sidebar.divider()
st.sidebar.subheader("📅 Filtros de Análisis")

fecha_min = df["Fecha"].min().to_pydatetime()
fecha_max = df["Fecha"].max().to_pydatetime()

rango_fechas = st.sidebar.date_input(
    "Selecciona el rango de fechas:",
    value=(fecha_min, fecha_max),
    min_value=fecha_min,
    max_value=fecha_max
)

if len(rango_fechas) == 2:
    fecha_inicio, fecha_fin = rango_fechas
    mask = (df["Fecha"] >= pd.Timestamp(fecha_inicio)) & (df["Fecha"] <= pd.Timestamp(fecha_fin))
    df = df.loc[mask]

st.sidebar.success("¡Datos validados y listos!")

# Cálculo de KPIs
inversion_total = df["Inversion_USD"].sum()
ingresos_totales = df["Ingresos_USD"].sum()
ganancia_neta = ingresos_totales - inversion_total
roas = ingresos_totales / inversion_total if inversion_total > 0 else 0
ventas_totales = df["Ventas_Realizadas"].sum()
cpa = inversion_total / ventas_totales if ventas_totales > 0 else 0

# Tarjetas de métricas
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Inversión en Ads", f"${inversion_total:,.2f}")
with col2:
    st.metric("Ingresos por Ventas", f"${ingresos_totales:,.2f}")
with col3:
    porcentaje_roi = (ganancia_neta / inversion_total) * 100 if inversion_total > 0 else 0
    st.metric("Ganancia Neta", f"${ganancia_neta:,.2f}", f"{porcentaje_roi:.1f}% ROI")
with col4:
    st.metric("ROAS", f"{roas:.2f}x")

st.divider()

# Recomendaciones de negocio
st.subheader("Inteligencia de Negocio")

if roas == 0:
    st.info("No hay suficientes datos para generar una recomendación.")
elif roas < 2.0:
    st.error(f"Alerta: Tu ROAS promedio es de {roas:.2f}x. Tus anuncios están muy caros o tu tasa de cierre es baja. Te recomiendo pausar las campañas con el CPA más alto (${cpa:.2f}) y probar nuevos textos.")
elif roas >= 2.0 and roas < 4.0:
    st.warning(f"Estable: Tu ROAS de {roas:.2f}x es saludable y tu Costo por Adquisición es de ${cpa:.2f}. Es momento de hacer pruebas A/B con nuevos videos para intentar superar la barrera del 4.0x.")
else:
    st.success(f"Felicitaciones: Tienes un ROAS fabuloso de {roas:.2f}x. El mercado está respondiendo perfecto. Deberías aumentar tu presupuesto diario en Meta Ads hoy mismo para maximizar la ganancia neta.")

st.divider()

# Gráficos 
# Cálculo de la ganancia acumulada 
df["Ganancia"] = df["Ingresos_USD"] - df["Inversion_USD"]
df["Ganancia_Acumulada"] = df["Ganancia"].cumsum()

col_grafico1, col_grafico2 = st.columns(2)

with col_grafico1:
    st.subheader("Tendencia Diaria")
    fig1 = px.line(
        df, x="Fecha", y=["Inversion_USD", "Ingresos_USD"], 
        labels={"value": "Dólares (USD)", "variable": "Métrica"},
        color_discrete_map={"Inversion_USD": "#EF553B", "Ingresos_USD": "#00CC96"}
    )
    st.plotly_chart(fig1, use_container_width=True)

with col_grafico2:
    st.subheader("Flujo de Caja Acumulado")
    fig2 = px.area( 
        df, x="Fecha", y="Ganancia_Acumulada",
        labels={"Ganancia_Acumulada": "Ganancia Neta ($)"},
        color_discrete_sequence=["#636EFA"]
    )
    st.plotly_chart(fig2, use_container_width=True)

st.divider()

# Datos crudos y exportación
st.subheader("Datos Detallados")
st.dataframe(df, use_container_width=True)

csv_export = df.to_csv(index=False).encode('utf-8')
st.download_button(
    label="📥 Descargar Reporte de Auditoría (CSV)",
    data=csv_export,
    file_name="reporte_auditoria_meta_ads.csv",
    mime="text/csv",
    help="Descarga los datos filtrados para abrirlos en Excel"
)