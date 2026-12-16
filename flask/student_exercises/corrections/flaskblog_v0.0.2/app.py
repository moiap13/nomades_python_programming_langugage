from functools import wraps
import json
from pathlib import Path

# import pandas as pd
from flask import (
    Flask,
    render_template,
    request,
    session,
    redirect,
    url_for,
    flash,
)

# import the firestore repository functions
from repositories.user_firestore import (
    get_user_by_firestore_id,
)
from repositories.post_firestore import (
    add_post,
    get_all,
    get_by_author,
    get_by_firestore_id,
    delete_post,
)

from helpers.decorators import authenticated
from models.user import User
from models.post import Post
from exceptions.post import PostNotFoundError

from routes.login import login_bp
from routes.user import user_bp
from config.firestore_connector import db

app = Flask(__name__)

# CURR_DIR: str = os.path.dirname(__file__)
# CREDS_FILE: str = os.path.join(CURR_DIR, "config", "creds.json")
# FIRESTORE_CREDS: str = os.path.join(CURR_DIR, "config", "firestore-creds.json")

CURR_DIR: Path = Path(__file__).parent
CREDS_FILE: Path = CURR_DIR / "config" / "creds.json"
FIRESTORE_CREDS: str = CURR_DIR / "config" / "firestore-creds.json"


with open(CREDS_FILE) as config_file:
    config: dict[str, str] = json.load(config_file)

app.config["SECRET_KEY"] = config["secret_key"]


@app.route("/")
def index():
    return render_template("index.html")


######################## POSTS ###############################
# This part is the post (article) part, here you will define the routes
# For listing and adding post in the system
@app.route("/post/add", methods=["GET", "POST"])
@authenticated
def post_add() -> str:
    if request.method == "POST":
        title: str = request.form.get("title", "")
        content: str = request.form.get("content", "")

        if not title or not content:
            flash("Please provide both title and content", "danger")
            return render_template("post/add_post.html")

        current_user: User = get_user_by_firestore_id(session["firestore_id"], db)
        post: Post = Post(title=title, content=content, author=current_user)
        added_post: Post = add_post(post, db)

        flash(f"Post successfully added with id='{added_post.id}'", "success")
        return redirect(url_for("post_list_my"))

    return render_template("post/add_post.html")


@app.route("/post/list")
@authenticated
def post_list() -> str:
    posts: list[Post] = get_all(db)
    return render_template("post/list_posts.html", posts=posts, page_title="All Posts")


@app.route("/post/list/my")
@authenticated
def post_list_my() -> str:
    current_user: User = User(id=session["firestore_id"])
    posts: list[Post] = get_by_author(current_user, db)
    return render_template("post/list_posts.html", posts=posts, page_title="My Posts")


@app.route("/post/<post_id>")
@authenticated
def post_detail(post_id: str) -> str:
    try:
        post: Post = get_by_firestore_id(post_id, db)
    except PostNotFoundError as e:
        flash(str(e), "danger")
        return redirect(url_for("post_list_my"))

    return render_template("post/post_detail.html", post=post)


@app.route("/post/delete/<post_id>", methods=["POST"])
@authenticated
def post_delete(post_id: str) -> str:
    try:
        post: Post = get_by_firestore_id(post_id, db)
    except PostNotFoundError:
        flash(f"Post with id='{post_id}' not found in database", "warning")
        return redirect(url_for("post_list_my"))

    if not post.is_author(session["firestore_id"]):
        flash(
            f"User with id={session['firestore_id']} can't delete post with id='{post_id}'",
            "danger",
        )
        return redirect(url_for("post_list_my"))

    delete_post(post_id, db)
    flash(f"Post with id='{post_id}' successfully deleted", "success")
    return redirect(url_for("post_list_my"))


# TODOD: (BONUS) Implement a route to update a post by its id
@app.route("/post/update/<post_id>", methods=["GET", "POST"])
@authenticated
def post_update(post_id: str) -> str:
    return ""


app.register_blueprint(login_bp)
app.register_blueprint(user_bp)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)
