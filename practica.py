import streamlit as st
import pandas as pd
from google.cloud import firestore
from google.oauth2 import service_account
from sqlalchemy import text
import json

# ---------------------------------------------------------------------------
# Conexión a Firestore (local con keys.json, producción con secrets.toml)
# ---------------------------------------------------------------------------
try:
    key_dict = json.loads(st.secrets["textkey"])
    creds = service_account.Credentials.from_service_account_info(key_dict)
    db = firestore.Client(credentials=creds, project="practica-learning-milton")
except Exception:
    db = firestore.Client.from_service_account_json("keys.json")


# ---------------------------------------------------------------------------
# Función de carga de todos los filmes (se llama al arranque)
# ---------------------------------------------------------------------------
def load_movies():
    movies_ref = list(db.collection(u"movies").stream())
    movies_dict = list(map(lambda m: m.to_dict(), movies_ref))
    return pd.DataFrame(movies_dict)


# Dataset base que se usará para llenar listas y filtrar
movies_df = load_movies()


# ---------------------------------------------------------------------------
# Encabezado principal
# ---------------------------------------------------------------------------
st.title("🎬 Dashboard de filmes — Netflix")
st.markdown("Explora, busca y filtra la base de datos de películas almacenada en Firestore.")

# ---------------------------------------------------------------------------
# 1. Checkbox en sidebar para visualizar todos los filmes
# ---------------------------------------------------------------------------
st.sidebar.header("Catálogo de filmes")
if st.sidebar.checkbox("Mostrar todos los filmes"):
    st.header("Catálogo completo")
    st.dataframe(movies_df)


# ---------------------------------------------------------------------------
# 2. Buscar filmes por título (case-insensitive, contiene)
# ---------------------------------------------------------------------------
st.sidebar.markdown("---")
st.sidebar.subheader("Buscar filme por título")
title_search = st.sidebar.text_input("título")
btn_title = st.sidebar.button("Buscar por título")

if btn_title and title_search:
    resultados = movies_df[movies_df["name"].str.contains(title_search, case=False, na=False)]
    st.header(f"Resultados para '{title_search}'")
    if len(resultados) == 0:
        st.warning("No se encontraron filmes con ese título.")
    else:
        st.write(f"Total encontrados: **{len(resultados)}**")
        st.dataframe(resultados)


# ---------------------------------------------------------------------------
# 3. Selectbox de directores + filtrar por director
# ---------------------------------------------------------------------------
st.sidebar.markdown("---")
st.sidebar.subheader("Filtrar por director")

if not movies_df.empty:
    directores = sorted(movies_df["director"].dropna().unique())
    director_sel = st.sidebar.selectbox("Selecciona director", directores)
    btn_director = st.sidebar.button("Filtrar por director")

    if btn_director:
        filtrados = movies_df[movies_df["director"] == director_sel]
        st.header(f"Filmes dirigidos por {director_sel}")
        st.write(f"Total encontrados: **{len(filtrados)}**")
        st.dataframe(filtrados)


# ---------------------------------------------------------------------------
# 4. Formulario para insertar un nuevo filme en Firestore
# ---------------------------------------------------------------------------
st.sidebar.markdown("---")
st.sidebar.subheader("Agregar nuevo filme")
new_name     = st.sidebar.text_input("Nombre")
new_genre    = st.sidebar.text_input("Género")
new_director = st.sidebar.text_input("Director")
new_company  = st.sidebar.text_input("Compañía")
btn_add      = st.sidebar.button("Agregar filme")

if btn_add:
    if new_name and new_genre and new_director and new_company:
        db.collection("movies").add({
            "name":     new_name,
            "genre":    new_genre,
            "director": new_director,
            "company":  new_company,
        })
        st.sidebar.success(f"Filme '{new_name}' agregado correctamente")
    else:
        st.sidebar.error("Completa todos los campos")


# ---------------------------------------------------------------------------
# 5. Libro de visitas con PostgreSQL (tabla people: email, comment)
# ---------------------------------------------------------------------------
st.markdown("---")
st.header("📖 Libro de visitas")

conn = st.connection("postgresql", type="sql")

# Formulario para agregar comentario
st.sidebar.markdown("---")
st.sidebar.subheader("Déjanos tu comentario")
email       = st.sidebar.text_input("email")
comment     = st.sidebar.text_input("comentario")
btn_comment = st.sidebar.button("Registrar comentario")

if btn_comment:
    if email and comment:
        with conn.session as session:
            session.execute(
                text("INSERT INTO people(email, comment) VALUES (:email, :comment)"),
                {"email": email, "comment": comment},
            )
            session.commit()
            st.sidebar.success("Comentario registrado correctamente")
    else:
        st.sidebar.error("Ingresa email y comentario")

# Botón para visualizar comentarios
st.sidebar.markdown("---")
if st.sidebar.button("Ver comentarios de visitantes"):
    df_comments = conn.query("SELECT * FROM people;", ttl="30m")
    st.subheader("Comentarios de los visitantes")
    st.dataframe(df_comments)
