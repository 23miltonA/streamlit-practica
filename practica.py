import streamlit as st
import pandas as pd
from google.cloud import firestore
from google.oauth2 import service_account
from sqlalchemy import text
import json

# conexion a firestore
try:
    key_dict = json.loads(st.secrets["textkey"])
    creds = service_account.Credentials.from_service_account_info(key_dict)
    db = firestore.Client(credentials=creds, project="practica-learning-milton")
except Exception:
    db = firestore.Client.from_service_account_json("keys.json")


def load_movies():
    movies_ref = list(db.collection(u"movies").stream())
    movies_dict = list(map(lambda m: m.to_dict(), movies_ref))
    return pd.DataFrame(movies_dict)


movies_df = load_movies()

st.title("Dashboard de filmes")
st.write("Explora, busca y filtra la base de filmes")

# checkbox para mostrar todos
st.sidebar.header("Catalogo")
if st.sidebar.checkbox("Mostrar todos los filmes"):
    st.header("Catalogo completo")
    st.dataframe(movies_df)

# busqueda por titulo
st.sidebar.markdown("---")
st.sidebar.subheader("Buscar filme")
title_search = st.sidebar.text_input("titulo")
btn_title = st.sidebar.button("Buscar por titulo")

if btn_title and title_search:
    resultados = movies_df[movies_df["name"].str.contains(title_search, case=False, na=False)]
    st.header("Resultados de busqueda: " + title_search)
    if len(resultados) == 0:
        st.warning("No se encontraron filmes con ese titulo")
    else:
        st.write("Total encontrados: " + str(len(resultados)))
        st.dataframe(resultados)

# filtro por director
st.sidebar.markdown("---")
st.sidebar.subheader("Filtrar por director")

if not movies_df.empty:
    directores = sorted(movies_df["director"].dropna().unique())
    director_sel = st.sidebar.selectbox("Selecciona director", directores)
    btn_director = st.sidebar.button("Filtrar por director")

    if btn_director:
        filtrados = movies_df[movies_df["director"] == director_sel]
        st.header("Filmes de " + director_sel)
        st.write("Total: " + str(len(filtrados)))
        st.dataframe(filtrados)

# agregar nuevo filme
st.sidebar.markdown("---")
st.sidebar.subheader("Agregar nuevo filme")
new_name = st.sidebar.text_input("Nombre")
new_genre = st.sidebar.text_input("Genero")
new_director = st.sidebar.text_input("Director")
new_company = st.sidebar.text_input("Compania")
btn_add = st.sidebar.button("Agregar filme")

if btn_add:
    if new_name and new_genre and new_director and new_company:
        db.collection("movies").add({
            "name": new_name,
            "genre": new_genre,
            "director": new_director,
            "company": new_company,
        })
        st.sidebar.success("Filme agregado: " + new_name)
    else:
        st.sidebar.error("Completa todos los campos")

# libro de visitas
st.markdown("---")
st.header("Libro de visitas")

conn = st.connection("postgresql", type="sql")

st.sidebar.markdown("---")
st.sidebar.subheader("Dejanos tu comentario")
email = st.sidebar.text_input("email")
comment = st.sidebar.text_input("comentario")
btn_comment = st.sidebar.button("Registrar comentario")

if btn_comment:
    if email and comment:
        with conn.session as session:
            session.execute(
                text("INSERT INTO people(email, comment) VALUES (:email, :comment)"),
                {"email": email, "comment": comment},
            )
            session.commit()
            st.sidebar.success("Comentario registrado")
    else:
        st.sidebar.error("Ingresa email y comentario")

st.sidebar.markdown("---")
if st.sidebar.button("Ver comentarios"):
    df_comments = conn.query("SELECT * FROM people;", ttl="30m")
    st.subheader("Comentarios de los visitantes")
    st.dataframe(df_comments)
