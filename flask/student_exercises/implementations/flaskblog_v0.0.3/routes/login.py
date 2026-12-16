import os, sys

sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from config.firestore_connector import db
from exceptions.user import UserNotFoundError
from helpers.random_password_generator import generate_password as generate_salt
from helpers.security import hash_pwd
from models.user import User
from repositories.user_firestore import get_user_by_uid, get_user_by_email, add_user

login_bp: Blueprint = Blueprint("login", __name__)


@login_bp.route("/signup")
def register_get():
    return render_template("login/register.html", form_values={})


@login_bp.route("/signup", methods=["POST"])
def register_post():
    """
    Register function should add a new user to the users.csv file
    """
    # get the user uid from form
    uid: str = request.form.get("uid", "").strip()
    # get the user password from form
    pwd: str = request.form.get("pwd", "").strip()
    # get the user password 2 from form
    pwd2: str = request.form.get("pwd2", "").strip()

    # get the remaining infomrations (firstname, lastname, email)
    firstname: str = request.form.get("firstname", "").strip()
    lastname: str = request.form.get("lastname", "").strip()
    email: str = request.form.get("email", "").strip()

    # validate that all the informations are sets
    # if uid == "" or not pwd or not pwd2 or not firstname or not lastname or not email:
    if "" in [uid, pwd, pwd2, firstname, lastname, email]:
        # return "Error: Please fill all the form's fields"
        return render_template(
            "login/register.html",
            error="Error: Please fill all the form's fields",
            form_values=request.form,
        )

    if "@" not in email:
        return render_template(
            "login/register.html",
            error=f"Error: Please provide a valid email address",
            form_values=request.form,
        )

    # Validate that the two passwords are the same
    # if different return "Password mismatch"
    if pwd != pwd2:
        flash("Error: Passwords mismatch", "danger")
        return render_template(
            "login/register.html",
            form_values=request.form,
        )

    # Use firestore repository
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

    # Use firestore repository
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

    # adapt user dictionnary to include new entries from register
    # use firestore repository
    user: User = add_user(
        User(
            firstname=firstname,
            lastname=lastname,
            email=email,
            uid=uid,
            pwd=h_pwd,
            salt=salt,
        ),
        db,
    )

    # Add loggedin in session
    session["loggedin"] = True
    # Add uid in session
    session["uid"] = uid
    # keep in session memory the firestore id, in the session's key `firestore_id`
    session["firestore_id"] = user.id
    # redirect to secret route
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
