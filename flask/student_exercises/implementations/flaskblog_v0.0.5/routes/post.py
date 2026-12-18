import os, sys

sys.path.append(os.path.dirname(os.path.dirname(__file__)))

import json

from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from AI.providers.google_gemini import GoogleAIProvider
from AI.providers.ollama import OllamaProvider
from AI.prompts import text_summary_prompt
from config.firestore_connector import db
from config.consts import CONFIG_CREDS
from forms.post import CreatePostForm
from helpers.decorators import authenticated
from exceptions.post import PostNotFoundError
from models.user import User
from models.post import Post
from repositories.user_firestore import get_user_by_firestore_id
from repositories.post_firestore import (
    add_post,
    get_by_firestore_id,
    get_all,
    get_by_author,
    delete_post,
)

post_bp = Blueprint("post", __name__, url_prefix="/post")

with open(CONFIG_CREDS) as f:
    config: dict[str, str] = json.load(f)

# _gemini_api_key = config["gemini_api_key"]
# _chief_redactor = GoogleAIProvider(_gemini_api_key)
_chief_redactor = OllamaProvider(model_name="qwen3.5:0.8b-mlx")


######################## POSTS ###############################
# This part is the post (article) part, here you will define the routes
# For listing and adding post in the system
@post_bp.route("/post/add", methods=["GET", "POST"])
@authenticated
def post_add() -> str:
    if request.method == "POST":
        form = CreatePostForm(request.form)
        if not form.validate():
            return render_template("post/add_post.html", form=form)

        title: str = form.title.data
        content: str = form.content.data
        content_summary: str = _chief_redactor.generate_text(
            text_summary_prompt(content)
        )
        category: str = _chief_redactor.generate_text(f"""
This is a blog post:

{content}

I want you to give me the proper category for this content.
Give me only the category as a string, no description.
        """)

        current_user: User = get_user_by_firestore_id(session["firestore_id"], db)
        post: Post = Post(
            title=title,
            content=content,
            content_summary=f"{category}: {content_summary}",
            author=current_user,
        )
        added_post: Post = add_post(post, db)

        flash(f"Post successfully added with id='{added_post.id}'", "success")
        return redirect(url_for("post.post_list_my"))

    return render_template("post/add_post.html", form=CreatePostForm())


@post_bp.route("/post/list")
@authenticated
def post_list() -> str:
    posts: list[Post] = get_all(db)
    return render_template("post/list_posts.html", posts=posts, page_title="All Posts")


@post_bp.route("/post/list/my")
@authenticated
def post_list_my() -> str:
    current_user: User = User(id=session["firestore_id"])
    posts: list[Post] = get_by_author(current_user, db)
    return render_template("post/list_posts.html", posts=posts, page_title="My Posts")


@post_bp.route("/post/<post_id>")
@authenticated
def post_detail(post_id: str) -> str:
    try:
        post: Post = get_by_firestore_id(post_id, db)
    except PostNotFoundError as e:
        flash(str(e), "danger")
        return redirect(url_for("post.post_list_my"))

    return render_template("post/post_detail.html", post=post)


@post_bp.route("/post/delete/<post_id>", methods=["POST"])
@authenticated
def post_delete(post_id: str) -> str:
    try:
        post: Post = get_by_firestore_id(post_id, db)
    except PostNotFoundError:
        flash(f"Post with id='{post_id}' not found in database", "warning")
        return redirect(url_for("post.post_list_my"))

    if not post.is_author(session["firestore_id"]):
        flash(
            f"User with id={session['firestore_id']} can't delete post with id='{post_id}'",
            "danger",
        )
        return redirect(url_for("post.post_list_my"))

    delete_post(post_id, db)
    flash(f"Post with id='{post_id}' successfully deleted", "success")
    return redirect(url_for("post.post_list_my"))


# TODOD: (BONUS) Implement a route to update a post by its id
@post_bp.route("/post/update/<post_id>", methods=["GET", "POST"])
@authenticated
def post_update(post_id: str) -> str:
    return ""
