"""
Exemple complet Flask + Streamlit (voir le notebook 56_flask_streamlit.ipynb).

Lancement (deux terminaux, dans ce dossier) :
    python app.py                        # Flask     -> http://localhost:8000
    streamlit run dashboard.py           # Streamlit -> http://localhost:8501

Les 4 connexions sont utilisées :
  1. lien        : bouton « Ouvrir en pleine page » (target="_blank")
  2. iframe      : le dashboard est intégré à la page Flask
  3. paramètres  : ?ville=... voyage de Flask vers Streamlit (boutons par ville)
  4. API JSON    : /api/temperatures, consommée par dashboard.py

Ports/adresses surchargeables par variables d'environnement :
    FLASK_PORT=8001 STREAMLIT_URL=http://localhost:8502 python app.py
"""

import os
from urllib.parse import quote

from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

# Adresse du serveur Streamlit, utilisée pour le lien et l'iframe.
STREAMLIT_URL = os.environ.get("STREAMLIT_URL", "http://localhost:8501")

# Données « métier » : ici en dur, dans un vrai projet elles viendraient
# d'une base de données — mais toujours côté Flask (source de vérité).
TEMPERATURES = [
    {"ville": "Zurich", "temp": 18, "latitude": 47.3769, "longitude": 8.5417},
    {"ville": "Genève", "temp": 21, "latitude": 46.2044, "longitude": 6.1432},
    {"ville": "Bâle", "temp": 20, "latitude": 47.5596, "longitude": 7.5886},
    {"ville": "Lausanne", "temp": 19, "latitude": 46.5197, "longitude": 6.6323},
    {"ville": "Berne", "temp": 17, "latitude": 46.9481, "longitude": 7.4474},
]


@app.route("/")
def accueil():
    villes = [t["ville"] for t in TEMPERATURES]

    # Connexion 3 : la ville choisie voyage dans l'URL (?ville=...).
    ville = request.args.get("ville", "Genève")
    if ville not in villes:  # on ne fait confiance qu'à nos propres villes
        ville = "Genève"

    # quote() encode les accents/espaces pour une URL valide.
    url_dashboard = f"{STREAMLIT_URL}/?ville={quote(ville)}"

    # Connexions 1 (lien) et 2 (iframe) : voir templates/index.html
    return render_template(
        "index.html",
        url_dashboard=url_dashboard,
        ville=ville,
        villes=villes,
    )


@app.route("/api/temperatures")
def api_temperatures():
    """Connexion 4 : les données de Flask, en JSON, pour Streamlit."""
    return jsonify(TEMPERATURES)


if __name__ == "__main__":
    port = int(os.environ.get("FLASK_PORT", "8000"))
    # debug désactivé par défaut (utile en Docker/production) ;
    # FLASK_DEBUG=1 pour le rechargement automatique en développement local.
    debug = os.environ.get("FLASK_DEBUG", "0") == "1"
    app.run(host="0.0.0.0", port=port, debug=debug)
