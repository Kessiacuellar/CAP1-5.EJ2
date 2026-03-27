# --- SIDEBAR: PARÁMETROS DE ENTRADA ---
st.sidebar.header("🔧 Parámetros del Sistema")
compra = st.sidebar.number_input("Precio de Compra (Bs)", value=24.0)
venta = st.sidebar.number_input("Precio de Venta (Bs)", value=33.0)
rescate = st.sidebar.number_input("Valor de Rescate (Bs)", value=18.0)
penalizacion = st.sidebar.number_input("Penalización por Faltante (Bs)", value=6.0)
dias_sim = st.sidebar.slider("Días a simular", 30, 365, 100)
seed = st.sidebar.number_input("Semilla Aleatoria", value=42)
