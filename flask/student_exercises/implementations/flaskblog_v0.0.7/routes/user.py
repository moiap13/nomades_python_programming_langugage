import os, sys

sys.path.append(os.path.dirname(os.path.dirname(__file__)))


from uuid import uuid4

from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from config.firestore_connector import db
from config.consts import UPLOAD_IMG_DIR
from exceptions.user import UserNotFoundError
from forms.user import UpdateUserForm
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
        form = UpdateUserForm(request.form, data=request.files)
        if not form.validate():
            return render_template("user/userupdate.html", form=form)

        firstname: str = form.firstname.data
        lastname: str = form.lastname.data
        uid: str = form.uid.data
        email: str = form.email.data

        if uid != user.uid:
            try:
                get_user_by_uid(uid, db)
            except UserNotFoundError:
                pass
            else:
                flash(f"User with uid='{uid}' already exists", "danger")
                return render_template("user/userupdate.html", form=form)

        if email != user.email:
            try:
                get_user_by_email(email, db)
            except UserNotFoundError:
                pass
            else:
                flash(f"User with email='{email}' already exists", "danger")
                return render_template("user/userupdate.html", form=form)

        user_update_data: dict[str, str] = {
            "firstname": firstname,
            "lastname": lastname,
            "uid": uid,
            "email": email,
        }

        pp = form.pp.data
        if pp:
            ext: str = pp.filename.split(".")[-1]
            pp_filename: str = f"{uuid4()}.{ext}"
            pp.save(UPLOAD_IMG_DIR / pp_filename)
            user_update_data["pp"] = pp_filename

        update_user(
            user_update_data,
            session["firestore_id"],
            db,
        )

        session["uid"] = uid

        flash("user successfully updated", "success")
        return redirect(url_for("user.user_info"))

    return render_template("user/userupdate.html", form=UpdateUserForm(obj=user))
