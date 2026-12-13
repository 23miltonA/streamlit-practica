import streamlit as st
import pandas as pd
from google.cloud import firestore
from google.oauth2 import service_account
from sqlalchemy import text
import json

# ---------------------------------------------------------------------------
# Conexión a Firestore
# ---------------------------------------------------------------------------
# En modo local se puede leer directo de keys.json. En producción (cloud) se
# leen las credenciales desde st.secrets["textkey"].
try:
    key_dict = json.loads(st.secrets["textkey"])
    creds = service_account.Credentials.from_service_account_info(key_dict)
    db = firestore.Client(credentials=creds, project="practica-learning-milton")
except Exception:
    db = firestore.Client.from_service_account_json("keys.json")

# ---------------------------------------------------------------------------
# Lectura inicial de la colección metas
# ---------------------------------------------------------------------------
st.title("LifeGoals — Administrador de metas")

metas_ref = list(db.collection(u"metas").stream())
metas_dict = list(map(lambda x: x.to_dict(), metas_ref))
metas_dataframe = pd.DataFrame(metas_dict)
st.subheader("Mis metas")
st.dataframe(metas_dataframe)

# ---------------------------------------------------------------------------
# CRUD de la colección metas
# ---------------------------------------------------------------------------
dbMetas = db.collection("metas")

st.header("Nueva meta")
meta = st.text_input("meta")
fecha = st.text_input("fecha mm/yyyy")
submit = st.button("Crear nueva meta")

if meta and fecha and submit:
    doc_ref = db.collection("metas").document(meta)
    doc_ref.set({
        "meta": meta,
        "fecha": fecha,
    })
    st.sidebar.write("Meta insertada correctamente")


def loadByName(meta):
    metas_ref = dbMetas.where(u"meta", u"==", meta)
    currentMeta = None
    for mymeta in metas_ref.stream():
        currentMeta = mymeta
    return currentMeta


# Buscar
st.sidebar.subheader("Buscar meta")
metaSearch = st.sidebar.text_input("meta")
btnFiltrar = st.sidebar.button("Buscar")
if btnFiltrar:
    doc = loadByName(metaSearch)
    if doc is None:
        st.sidebar.write("Meta no existe")
    else:
        st.sidebar.write(doc.to_dict())

# Eliminar
st.sidebar.markdown("""---""")
btnEliminar = st.sidebar.button("Eliminar")
if btnEliminar:
    deletename = loadByName(metaSearch)
    if deletename is None:
        st.sidebar.write(f"{metaSearch} no existe")
    else:
        dbMetas.document(deletename.id).delete()
        st.sidebar.write(f"{metaSearch} eliminado")

# Actualizar
st.sidebar.markdown("""---""")
newMeta = st.sidebar.text_input("Actualizar meta")
newFecha = st.sidebar.text_input("Actualizar fecha")
btnActualizar = st.sidebar.button("Actualizar")
if btnActualizar:
    updateMeta = loadByName(metaSearch)
    if updateMeta is None:
        st.sidebar.write(f"{metaSearch} no existe")
    else:
        myupdateMeta = dbMetas.document(updateMeta.id)
        myupdateMeta.update({
            "meta": newMeta,
            "fecha": newFecha,
        })
        st.sidebar.write("meta actualizada")

# ---------------------------------------------------------------------------
# Libro de visitas (PostgreSQL)
# ---------------------------------------------------------------------------
st.markdown("""---""")
conn = st.connection("postgresql", type="sql")

st.header("Registro Visitas")
usuario = st.text_input("usuario")
comentario = st.text_input("comentario")
submitVisita = st.button("Crear nueva visita")

if usuario and comentario and submitVisita:
    with conn.session as session:
        session.execute(
            text("INSERT INTO visitas(usuario, comentario) VALUES (:usuario, :comentario)"),
            {"usuario": usuario, "comentario": comentario},
        )
        session.commit()
        st.write("Visita registrada correctamente")

if st.button("Query Postgresql table"):
    df = conn.query("SELECT * FROM visitas;", ttl="30m")
    st.dataframe(df)
