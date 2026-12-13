# streamlit-practica

Reto del modulo de Desarrollo Web para portal de Inteligencia Analitica.

Dashboard de filmes hecho con Streamlit, usando Firestore para la base de filmes y PostgreSQL (Aiven) para el libro de visitas.

App en produccion: https://practica-milton.streamlit.app

## Correrlo local

```
python3.12 -m venv practica-env
source practica-env/bin/activate
pip install -r requirements.txt
streamlit run practica.py
```

Requiere `keys.json` de Firebase y `.streamlit/secrets.toml` con las credenciales.
