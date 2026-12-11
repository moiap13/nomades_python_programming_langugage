import os
import hashlib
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

# Connection a firebase
import firebase_admin
from firebase_admin import credentials, firestore

# TODO: import the firestore repository functions
from repositories.user_csv import CSV_FILE, get_user_by_email, get_user_by_uid, add_user
from helpers.random_password_generator import generate_password as generate_salt
from helpers.security import hash_pwd

app = Flask(__name__)

# CURR_DIR: str = os.path.dirname(__file__)
# CREDS_FILE: str = os.path.join(CURR_DIR, "config", "creds.json")
# FIRESTORE_CREDS: str = os.path.join(CURR_DIR, "config", "firestore-creds.json")

CURR_DIR: Path = Path(__file__).parent
CREDS_FILE: Path = CURR_DIR / "config" / "creds.json"
FIRESTORE_CREDS: str = CURR_DIR / "config" / "firestore-creds.json"

_cred = credentials.Certificate(FIRESTORE_CREDS)
firebase_admin.initialize_app(_cred)
db = firestore.client()
print(db)

with open(CREDS_FILE) as config_file:
    config: dict[str, str] = json.load(config_file)

app.config["SECRET_KEY"] = config["secret_key"]


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/signup", methods=["GET"])
def register_get():
    """
    Register function should add a new user to the users.csv file
    """
    return render_template("login/register.html", form_values={})


@app.route("/signup", methods=["POST"])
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

    # TODO: Use firestore repository
    if get_user_by_uid(uid, CSV_FILE):
        return render_template(
            "login/register.html",
            error=f"Error: User with uid='{uid}' already exists",
            form_values=request.form,
        )

    # TODO: Use firestore repository
    if get_user_by_email(email, CSV_FILE):
        return render_template(
            "login/register.html",
            error=f"Error: User with email='{email}' already exists",
            form_values=request.form,
        )

    # Open in "a" mode the users csv file using the constant CSV_FILE
    salt: str = generate_salt(True, False, False, False, 10)
    h_pwd: str = hash_pwd(pwd, salt)

    # adapt user dictionnary to include new entries from register
    # TODO: Use firestore repository
    add_user(
        {
            "uid": uid,
            "pwd": h_pwd,
            "salt": salt,
            "firstname": firstname,
            "lastname": lastname,
            "email": email,
        },
        CSV_FILE,
    )

    # Add loggedin in session
    session["loggedin"] = True
    # Add uid in session
    session["uid"] = uid
    # TODO: keep in session memory the firestore id, in the session's key `firestore_id`
    # redirect to secret route
    flash("User registration successfull", "success")
    return redirect(url_for("user_info"))


@app.route("/signin", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        uid: str = request.form.get("uid", "")
        pwd: str = request.form.get("pwd", "")

        if not uid or not pwd:
            return "Error: Please fill out the form"

        # Open in "r" mode the users csv file using the constant CSV_FILE

        # TODO: Use firestore repository
        user: dict[str, str] = get_user_by_uid(uid, CSV_FILE)
        if not user:
            # TODO: Use firestore repository
            user: dict[str, str] = get_user_by_email(uid, CSV_FILE)

        if user:
            h_pwd: str = hash_pwd(pwd, user["salt"])
            if user["pwd"] == h_pwd:
                # if login successful -> return "Login successful"

                # Add loggedin in session
                session["loggedin"] = True
                # Add uid in session
                session["uid"] = user["uid"]
                # TODO: keep in session memory the firestore id, in the session's key `firestore_id`
                # redirect to secret route
                flash("Login successfull", "success")
                return redirect(url_for("user_info"))

        flash("Wrong credentials", "warning")
    return render_template("login/login.html")


@app.route("/signout")
def logout():
    # create signout logic
    session["loggedin"] = False
    session.pop("loggedin")
    session.clear()
    flash("Logout successfull", "success")
    return redirect(url_for("login"))


@app.route("/secret")
def private():
    if not session.get("loggedin", False):
        # Redirect to login
        flash("Please login first", "warning")
        return redirect(url_for("login"))

    return f"Welcome to the private part {session['uid']}"


# create a new private route (/user/info) to displays user informations
# THis route should be private (not public, meaning secured by authentication)
# The user infomrations will be the one given by the register:
# - Firstname
# - Lastname
# - Email
# - Username
# - Password
@app.route("/user/info")
def user_info() -> str:
    if not session.get("loggedin", False):
        # Redirect to login
        flash("Please login first", "warning")
        return redirect(url_for("login"))

    # TODO: Use firestore repository (use the get_by_firestore_id function)
    user: dict[str, str] = get_user_by_uid(session["uid"], CSV_FILE)
    if not user:
        # Should never happen
        return f"Error: user with uid='{session['uid']}' does not exits in csv file"

    return render_template("user/userinfo.html", user=user)


# TODO: create a new private route (/user/update) to update user informations
# This route should be private (not public, meaning secured by authentication)
# The user should be able to update their informations:
# - Firstname
# - Lastname
# - Email
# - Username


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)
