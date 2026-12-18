"""
Dashboard Streamlit de l'exemple Flask + Streamlit (notebook 56).

Lancement (deuxième terminal, dans ce dossier) :
    streamlit run dashboard.py     # -> http://localhost:8501

Il reçoit la ville depuis Flask (paramètre ?ville=..., connexion 3)
et ses données depuis l'API JSON de Flask (connexion 4).

Adresse de l'API surchargeable :
    FLASK_API_URL=http://localhost:8001/api/temperatures streamlit run dashboard.py
"""

import os

import pandas as pd
import requests
import streamlit as st

API_URL = os.environ.get(
    "FLASK_API_URL", "http://localhost:8000/api/temperatures"
)

st.set_page_config(page_title="Dashboard météo", layout="wide")

# --- Connexion 3 : Flask -> Streamlit, via l'URL ---------------------------
ville = st.query_params.get("ville", "Genève")

st.title("Dashboard météo suisse")
st.write(f"Ville sélectionnée (envoyée par Flask) : **{ville}**")

# --- Connexion 4 : Streamlit -> Flask, via l'API JSON ----------------------
try:
    reponse = requests.get(API_URL, timeout=5)
    reponse.raise_for_status()
    donnees = reponse.json()
except requests.RequestException as e:
    st.error(f"API Flask injoignable ({API_URL}) : {e}")
    st.stop()  # on arrête proprement plutôt que d'afficher une erreur moche

df = pd.DataFrame(donnees)

# --- Affichage -------------------------------------------------------------
ligne = df[df["ville"] == ville]
if ligne.empty:
    st.warning(f"Ville « {ville} » introuvable dans les données de Flask.")
else:
    st.metric(label=f"Température à {ville}", value=f"{ligne.iloc[0]['temp']}°C")

st.subheader("Toutes les villes")
st.dataframe(df)

st.subheader("Graphique")
st.bar_chart(df, x="ville", y="temp")

st.subheader("Carte")
st.map(df, latitude="latitude", longitude="longitude")

with st.expander("JSON brut reçu de Flask"):
    st.json(donnees)
