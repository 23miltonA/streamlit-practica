# Dashboard de filmes — Streamlit + Firestore + PostgreSQL

Aplicación interactiva que consume una base de datos de películas almacenada en Firestore y un libro de visitas en PostgreSQL (Aiven), desplegada en Streamlit Cloud.

Reto del Módulo 11 del programa de Certificación en Ciencia de Datos — Tec de Monterrey.

## 🚀 App en producción

**https://practica-milton.streamlit.app**

## 🎯 Funcionalidades

- Visualizar el catálogo completo de 20+ películas (checkbox).
- Búsqueda de filmes por título (coincidencia parcial, case-insensitive).
- Filtro por director con conteo de resultados.
- Formulario para agregar nuevas películas a Firestore.
- Libro de visitas con PostgreSQL: registro y consulta de comentarios.

## 🧱 Stack

| Capa | Tecnología |
|---|---|
| Frontend | Streamlit |
| NoSQL | Google Firestore |
| SQL | PostgreSQL (Aiven) |
| Hosting | share.streamlit.io |
| Lenguaje | Python 3.12 |

## 📁 Estructura

```
.
├── practica.py        # App Streamlit
├── requirements.txt   # Dependencias
├── convertKeys.py     # Convierte keys.json → secrets.toml
└── .gitignore         # Excluye venv, keys.json y .streamlit/
```

## 🔧 Correr localmente

```bash
python3.12 -m venv practica-env
source practica-env/bin/activate
pip install -r requirements.txt

# Colocar keys.json (service account de Firebase) en el root
# Y configurar .streamlit/secrets.toml con credenciales Firebase + PostgreSQL

streamlit run practica.py
```
