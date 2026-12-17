import os, sys

sys.path.append(os.path.dirname(os.path.dirname(__file__)))


from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from config.firestore_connector import db
from config.consts import UPLOAD_IMG_DIR
from exceptions.user import UserNotFoundError
from helpers.decorators import authenticated
from models.user import User
from repositories.user_firestore import (
    get_user_by_email,
    get_user_by_firestore_id,
    get_user_by_uid,
    update_user,
)

user_bp = Blueprint("user", __name__, url_prefix="/user")


@user_bp.route("/info")
@authenticated
def user_info() -> str:
    try:
        user: User = get_user_by_firestore_id(session["firestore_id"], db)
    except UserNotFoundError:
        return f"Error: user with uid='{session['uid']}' does not exits in csv file"

    user_data: dict = user.to_dict()

    if user_data.get("pp") and (UPLOAD_IMG_DIR / user_data.get("pp")).exists():
        user_data["pp"] = url_for(
            "static", filename=f'imgs/uploads/{user_data.get("pp")}'
        )
    else:
        user_data["pp"] = user.get_ui_avatars_url()

    return render_template("user/userinfo.html", user=user_data)


@user_bp.route("/update", methods=["GET", "POST"])
@authenticated
def user_update() -> str:

    try:
        user: User = get_user_by_firestore_id(session["firestore_id"], db)
    except UserNotFoundError:
        return f"Error: user with uid='{session['uid']}' does not exits in csv file"

    if request.method == "POST":
        firstname: str = request.form.get("firstname")
        lastname: str = request.form.get("lastname")
        uid: str = request.form.get("uid")
        email: str = request.form.get("email")

        if not firstname or not lastname or not uid or not email:
            flash("Please fill out the form", "danger")
            return render_template("user/userupdate.html", user=user)

        if "@" not in email:
            flash("Please provide a valid email adress", "danger")
            return render_template("user/userupdate.html", user=user)

        if uid != user.uid:
            try:
                get_user_by_uid(uid, db)
            except UserNotFoundError:
                pass
            else:
                flash(f"User with uid='{uid}' already exists", "danger")
                return render_template("user/userupdate.html", user=user)

        if email != user.email:
            try:
                get_user_by_email(email, db)
            except UserNotFoundError:
                pass
            else:
                flash(f"User with email='{email}' already exists", "danger")
                return render_template("user/userupdate.html", user=user)

        update_user(
            {
                "firstname": firstname,
                "lastname": lastname,
                "uid": uid,
                "email": email,
            },
            session["firestore_id"],
            db,
        )

        flash("user successfully updated", "success")
        return redirect(url_for("user.user_info"))

    return render_template("user/userupdate.html", user=user)
