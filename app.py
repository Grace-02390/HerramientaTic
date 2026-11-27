import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Panel - Clínica Dental Sonrisa Ica", page_icon="🦷", layout="wide")
st.title("🦷 Panel de la Clínica Dental Sonrisa Ica")

# URL del CSV publicado de la hoja "Registro" (Archivo > Compartir > Publicar en la web > CSV)
try:
    CSV_URL = st.secrets.get("CSV_URL", "")
except Exception:
    CSV_URL = ""
CSV_URL = st.sidebar.text_input("URL del CSV publicado", value=CSV_URL)
if st.sidebar.button("🔄 Actualizar datos"):
    st.cache_data.clear()

@st.cache_data(ttl=60)
def cargar(url):
    df = pd.read_csv(url)
    df.columns = [c.strip().lower() for c in df.columns]
    df["fecha"] = pd.to_datetime(df["fecha"], errors="coerce")
    df["dia"] = df["fecha"].dt.date
    return df

if not CSV_URL:
    st.info("Pega en la barra lateral la URL del CSV publicado de la hoja Registro.")
    st.stop()

df = cargar(CSV_URL)
consultas = df[df["estado"] == "consulta"]
citas = df[df["estado"] == "cita"]
ar = df[df["estado"] == "ar"]

c1, c2, c3, c4 = st.columns(4)
c1.metric("Consultas", len(consultas))
c2.metric("Citas agendadas", len(citas))
c3.metric("Simulaciones AR", len(ar))
c4.metric("Conversión consulta → cita", f"{(len(citas) / len(consultas) * 100) if len(consultas) else 0:.0f}%")

a, b = st.columns(2)
with a:
    st.subheader("Consultas por día")
    if len(consultas):
        st.bar_chart(consultas.groupby("dia").size())
with b:
    st.subheader("Temas más preguntados")
    if len(consultas):
        t = consultas["categoria"].fillna("sin_categoria").value_counts().reset_index()
        t.columns = ["categoria", "total"]
        st.plotly_chart(px.bar(t, x="total", y="categoria", orientation="h"), use_container_width=True)

c, d = st.columns(2)
with c:
    st.subheader("Respondido por hoja vs IA")
    if len(consultas):
        r = consultas["respondio_por"].value_counts().reset_index()
        r.columns = ["origen", "total"]
        st.plotly_chart(px.pie(r, names="origen", values="total", hole=0.45), use_container_width=True)
with d:
    st.subheader("Citas por tratamiento")
    if len(citas):
        tr = citas["tratamiento"].fillna("sin dato").value_counts().reset_index()
        tr.columns = ["tratamiento", "total"]
        st.plotly_chart(px.bar(tr, x="tratamiento", y="total"), use_container_width=True)
    else:
        st.caption("Aún no hay citas registradas.")

st.subheader("Embudo")
st.plotly_chart(go.Figure(go.Funnel(y=["Consultas", "Simulaciones AR", "Citas"], x=[len(consultas), len(ar), len(citas)])), use_container_width=True)

st.subheader("Próximas citas")
if len(citas):
    st.dataframe(citas[["fecha_cita", "tratamiento", "chat_id"]].sort_values("fecha_cita"), use_container_width=True)
