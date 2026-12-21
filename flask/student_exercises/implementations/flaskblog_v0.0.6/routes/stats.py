from flask import Blueprint, render_template, request
import pandas as pd
import plotly.express as px
import folium

stats_bp = Blueprint("stats", __name__, url_prefix="/stats")

STATS_DATA = {
    "ville": ["Zurich", "Genève", "Bâle", "Lausanne", "Berne"],
    "temp": [18, 21, 20, 19, 17],  # en °C (données d'exemple)
    "latitude": [47.3769, 46.2044, 47.5596, 46.5197, 46.9481],
    "longitude": [8.5417, 6.1432, 7.5886, 6.6323, 7.4474],
}

df = pd.DataFrame(STATS_DATA)


@stats_bp.route("/")
def stats_index() -> str:
    cities: list[str] = request.args.getlist("ville")
    df_filtered = df[df["ville"].isin(cities)] if cities else df

    cities_temp_bar = px.bar(
        df_filtered,
        x="ville",
        y="temp",
        labels={"ville": "Villes", "temp": "Temperature (°C)"},
        title="Temperature per cities",
    )

    m = folium.Map(location=[46.80111, 8.22667], zoom_start=8)

    for _, row in df_filtered.iterrows():
        folium.Marker(
            location=[row.latitude, row.longitude],
            tooltip=row.ville,
            popup=render_template("stats/components/marker_popup.html", temp=row.temp),
        ).add_to(m)

    return render_template(
        "stats/index.html",
        villes=df["ville"].tolist(),
        cities_temp_table=df_filtered.to_html(
            classes="table table-stripped", index=False
        ),
        cities_temp_bar=cities_temp_bar.to_html(
            full_html=False, include_plotlyjs="cdn"
        ),
        map_html=m._repr_html_(),
    )
