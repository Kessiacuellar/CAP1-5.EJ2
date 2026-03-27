import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# Configuración de la página
st.set_page_config(page_title="Simulación Monte Carlo - Inventarios", layout="wide")

# --- TÍTULO Y CONTEXTO ---
st.title("📊 Optimización de Inventario: Supermercado Inteligente")
st.markdown("""
Esta aplicación simula el comportamiento de la demanda diaria de packs de leche para determinar la política de 
inventario óptima mediante el método de **Monte Carlo**. [cite: 115, 123]
""")

# --- SIDEBAR: PARÁMETROS DE ENTRADA ---
st.sidebar.header("🔧 Parámetros del Sistema")
compra = st.sidebar.number_input("Precio de Compra (Bs)", value=24.0) [cite: 120, 153]
venta = st.sidebar.number_input("Precio de Venta (Bs)", value=33.0) [cite: 120, 154]
rescate = st.sidebar.number_input("Valor de Rescate (Bs)", value=18.0) [cite: 120, 155]
penalizacion = st.sidebar.number_input("Penalización por Faltante (Bs)", value=6.0) [cite: 120, 156]
dias_sim = st.sidebar.slider("Días a simular", 30, 365, 100) [cite: 139, 157]
seed = st.sidebar.number_input("Semilla Aleatoria", value=42) [cite: 167]

# --- DATOS DE LA DEMANDA ---
st.sidebar.subheader("📈 Distribución de Demanda")
data_demanda = {
    "Demanda": [40, 50, 60, 70, 80, 90],
    "Probabilidad": [0.10, 0.20, 0.30, 0.25, 0.10, 0.05]
} [cite: 119]
df_dist = pd.DataFrame(data_demanda)
df_dist['Prob. Acumulada'] = df_dist['Probabilidad'].cumsum()

# --- LÓGICA DE SIMULACIÓN ---
def simular_politica(q_inicial, n_dias, semilla):
    np.random.seed(semilla)
    resultados = []
    
    for dia in range(1, n_dias + 1):
        r = np.random.random()
        # Transformación de número aleatorio a demanda discreta [cite: 133]
        demanda = df_dist[df_dist['Prob. Acumulada'] >= r].iloc[0]['Demanda']
        
        vendido = min(q_inicial, demanda)
        sobrante = max(0, q_inicial - demanda)
        faltante = max(0, demanda - q_inicial)
        
        # Cálculos económicos [cite: 135, 136, 137]
        ingresos = vendido * venta
        costo_compra = q_inicial * compra
        ingreso_rescate = sobrante * rescate
        costo_faltante = faltante * penalizacion
        
        utilidad = ingresos - costo_compra + ingreso_rescate - costo_faltante
        
        resultados.append({
            "Día": dia, "Demanda": demanda, "Vendido": vendido,
            "Sobrante": sobrante, "Faltante": faltante, "Utilidad": utilidad
        })
    
    return pd.DataFrame(resultados)

# --- EJECUCIÓN ---
politicas = [50, 60, 70, 80, 90] [cite: 121]
resumen_final = []
detalle_simulaciones = {}

for q in politicas:
    df_sim = simular_politica(q, dias_sim, seed)
    detalle_simulaciones[q] = df_sim
    
    resumen_final.append({
        "Q": q,
        "Utilidad Promedio": df_sim['Utilidad'].mean(),
        "Utilidad Total": df_sim['Utilidad'].sum(),
        "Frec. Faltante (%)": (df_sim['Faltante'] > 0).mean() * 100,
        "Prom. Sobrante": df_sim['Sobrante'].mean(),
        "Prom. Faltante": df_sim['Faltante'].mean()
    })

df_resumen = pd.DataFrame(resumen_final)

# --- VISUALIZACIONES ---
col1, col2 = st.columns(2)

with col1:
    st.subheader("💰 Utilidad Promedio por Política")
    fig_util = px.bar(df_resumen, x='Q', y='Utilidad Promedio', 
                     color='Utilidad Promedio', text_auto='.2f',
                     color_continuous_scale='Greens') [cite: 164]
    st.plotly_chart(fig_util, use_container_width=True)

with col2:
    st.subheader("⚠️ Frecuencia de Faltantes")
    fig_falt = px.line(df_resumen, x='Q', y='Frec. Faltante (%)', markers=True) [cite: 165]
    st.plotly_chart(fig_falt, use_container_width=True)

# --- COMPARATIVA DETALLADA ---
st.subheader("📋 Tabla Comparativa de Políticas")
st.table(df_resumen.style.highlight_max(axis=0, subset=['Utilidad Promedio'])) [cite: 160]

# --- EVOLUCIÓN DIARIA ---
st.divider()
q_sel = st.selectbox("Seleccione política para ver detalle diario:", politicas)
df_sel = detalle_simulaciones[q_sel]

st.subheader(f"📅 Evolución Diaria (Política Q = {q_sel})")
fig_evol = go.Figure()
fig_evol.add_trace(go.Scatter(x=df_sel['Día'], y=df_sel['Demanda'], name="Demanda", line=dict(color='blue')))
fig_evol.add_trace(go.Bar(x=df_sel['Día'], y=df_sel['Utilidad'], name="Utilidad", marker_color='rgba(0, 200, 0, 0.5)'))
st.plotly_chart(fig_evol, use_container_width=True) [cite: 166]

# --- INTERPRETACIÓN AUTOMÁTICA ---
st.divider()
mejor_q = df_resumen.loc[df_resumen['Utilidad Promedio'].idxmax(), 'Q']
st.success(f"### 🏆 Recomendación Técnica: Política Q = {mejor_q}")
st.markdown(f"""
La política de **{mejor_q} packs** es la más rentable para el supermercado bajo los parámetros actuales. [cite: 147, 161]
* **Razón del éxito:** Maximiza el balance entre el margen de venta y los costos por exceso de stock o penalización por faltantes. [cite: 169]
* **Riesgo asociado:** Presenta una frecuencia de quiebre de stock del **{df_resumen.loc[df_resumen['Q']==mejor_q, 'Frec. Faltante (%)'].values[0]:.1f}%**. [cite: 170]
""")