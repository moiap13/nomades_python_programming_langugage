import json
from pathlib import Path

from flask import Flask, render_template

from routes.login import login_bp
from routes.user import user_bp
from routes.post import post_bp
from routes.stats import stats_bp

app = Flask(__name__)

CURR_DIR: Path = Path(__file__).parent
CREDS_FILE: Path = CURR_DIR / "config" / "creds.json"
FIRESTORE_CREDS: str = CURR_DIR / "config" / "firestore-creds.json"


with open(CREDS_FILE) as config_file:
    config: dict[str, str] = json.load(config_file)

app.config["SECRET_KEY"] = config["secret_key"]


@app.route("/")
def index():
    return render_template("index.html")


app.register_blueprint(login_bp)
app.register_blueprint(user_bp)
app.register_blueprint(post_bp)
app.register_blueprint(stats_bp)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)
