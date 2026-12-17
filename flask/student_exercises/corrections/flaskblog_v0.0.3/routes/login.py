import os, sys

sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from uuid import uuid4

from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from config.firestore_connector import db
from config.consts import UPLOAD_IMG_DIR
from exceptions.user import UserNotFoundError
from forms.login import RegisterForm
from helpers.random_password_generator import generate_password as generate_salt
from helpers.security import hash_pwd
from models.user import User
from repositories.user_firestore import get_user_by_uid, get_user_by_email, add_user

login_bp: Blueprint = Blueprint("login", __name__)

ACCEPTED_IMGS_TYPES: list[str] = ["image/jpg", "image/jpeg", "image/png"]


@login_bp.route("/signup")
def register_get():
    form = RegisterForm()
    return render_template("login/register.html", form=form)


@login_bp.route("/signup", methods=["POST"])
def register_post():
    """
    Register function should add a new user to the users.csv file
    """
    form = RegisterForm(request.form, data=request.files)
    if not form.validate():
        return render_template("login/register.html", form=form)

    uid: str = form.uid.data
    pwd: str = form.pwd.data
    firstname: str = form.firstname.data
    lastname: str = form.lastname.data
    email: str = form.email.data

    try:
        get_user_by_uid(uid, db)
    except UserNotFoundError:
        pass
    else:
        return render_template(
            "login/register.html",
            error=f"Error: User with uid='{uid}' already exists",
            form_values=request.form,
        )

    try:
        get_user_by_email(email, db)
    except UserNotFoundError:
        pass
    else:
        return render_template(
            "login/register.html",
            error=f"Error: User with email='{email}' already exists",
            form_values=request.form,
        )

    salt: str = generate_salt(True, False, False, False, 10)
    h_pwd: str = hash_pwd(pwd, salt)

    pp = form.pp.datay
    if pp and pp.content_type in ACCEPTED_IMGS_TYPES:
        ext: str = pp.filename.split(".")[-1]
        pp_filename: str = f"{uuid4()}.{ext}"  # uuid4() + "." + ext
        pp.save(UPLOAD_IMG_DIR / pp_filename)

    user: User = add_user(
        User(
            firstname=firstname,
            lastname=lastname,
            email=email,
            uid=uid,
            pwd=h_pwd,
            salt=salt,
            pp=pp_filename if pp else "",
        ),
        db,
    )

    session["loggedin"] = True
    session["uid"] = uid
    session["firestore_id"] = user.id

    flash("User registration successfull", "success")
    return redirect(url_for("user.user_info"))


@login_bp.route("/signin", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        uid: str = request.form.get("uid", "")
        pwd: str = request.form.get("pwd", "")

        if not uid or not pwd:
            return "Error: Please fill out the form"

        # Use firestore repository
        try:
            user: User = get_user_by_uid(uid, db)
        except UserNotFoundError:
            try:
                user: User = get_user_by_email(uid, db)
            except UserNotFoundError:
                flash("Wrong Credentials", "warning")
                return render_template("login/login.html")

        h_pwd: str = hash_pwd(pwd, user.salt)
        if user.pwd == h_pwd:
            # if login successful -> return "Login successful"

            # Add loggedin in session
            session["loggedin"] = True
            # Add uid in session
            session["uid"] = user.uid
            # keep in session memory the firestore id, in the session's key `firestore_id`
            session["firestore_id"] = user.id
            # redirect to secret route
            flash("Login successfull", "success")
            return redirect(url_for("user.user_info"))

    return render_template("login/login.html")


@login_bp.route("/signout")
def logout():
    # create signout logic
    session["loggedin"] = False
    session.pop("loggedin")
    session.clear()
    flash("Logout successfull", "success")
    return redirect(url_for("login.login"))
