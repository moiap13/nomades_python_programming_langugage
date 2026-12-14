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

# import the firestore repository functions
from repositories.user_firestore import get_user_by_email, get_user_by_firestore_id, get_user_by_uid, add_user, update_user
from helpers.random_password_generator import generate_password as generate_salt
from helpers.security import hash_pwd
from models.user import User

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

    # Use firestore repository
    if get_user_by_uid(uid, db):
        return render_template(
            "login/register.html",
            error=f"Error: User with uid='{uid}' already exists",
            form_values=request.form,
        )

    # Use firestore repository
    if get_user_by_email(email, db):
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
        firstname=firstname, lastname=lastname, email=email,
        uid=uid, pwd=h_pwd, salt=salt,
      ), db
    )

    # Add loggedin in session
    session["loggedin"] = True
    # Add uid in session
    session["uid"] = uid
    # keep in session memory the firestore id, in the session's key `firestore_id`
    session["firestore_id"] = user.id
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

        # Use firestore repository
        user: User = get_user_by_uid(uid, db)
        if not user:
            # Use firestore repository
            user: User = get_user_by_email(uid, db)

        if user:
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

    # Use firestore repository (use the get_by_firestore_id function)
    user: User = get_user_by_firestore_id(session['firestore_id'], db)
    if not user:
        # Should never happen
        return f"Error: user with uid='{session['uid']}' does not exits in csv file"

    return render_template("user/userinfo.html", user=user.to_dict())


# create a new private route (/user/update) to update user informations
# This route should be private (not public, meaning secured by authentication)
# The user should be able to update their informations:
# - Firstname
# - Lastname
# - Email
# - Username
@app.route("/user/update", methods=["GET", "POST"])
def user_update() -> str:
  if not session.get("loggedin", False):
    # Redirect to login
    flash("Please login first", "warning")
    return redirect(url_for("login"))
  
  user: User = get_user_by_firestore_id(session['firestore_id'], db)
  if not user:
    # Should never happen
    return f"Error: user with uid='{session['uid']}' does not exits in csv file"
      
  if request.method == "POST":
    firstname: str = request.form.get('firstname')
    lastname: str = request.form.get('lastname')
    uid: str = request.form.get('uid')
    email: str = request.form.get('email')

    if not firstname or not lastname or not uid or not email:
        flash("Please fill out the form", "danger")
        return render_template('user/userupdate.html', user=user)

    if '@' not in email:
        flash("Please provide a valid email adress", "danger")
        return render_template('user/userupdate.html', user=user)

    if uid != user.uid and get_user_by_uid(uid, db):
        flash(f"User with uid='{uid}' already exists", "danger")
        return render_template('user/userupdate.html', user=user)
    
    if email != user.email and get_user_by_email(email, db):
        flash(f"User with email='{email}' already exists", "danger")
        return render_template('user/userupdate.html', user=user)
    
    update_user({
        'firstname': firstname,
        'lastname': lastname,
        'uid': uid,
        'email': email,
    }, session['firestore_id'], db)

    flash('user successfully updated', "success")
    return redirect(url_for('user_info'))

  return render_template('user/userupdate.html', user=user)

######################## POSTS ###############################
# This part is the post (article) part, here you will define the routes
# For listing and adding post in the system

@app.route('/post/add', methods=['GET', 'POST'])
def post_add() -> str:
  # TODO: implement the route to add a new post
  # This route should be private (not public)
  # The GET method return the page with the formular to send post title and content
  # The POST method add the post sent from the formular:
  #   set the author as the authenticated user
  #   Add the post to the firestore database
  

  # GET
  return render_template('post/add_post.html')

@app.route('/post/list')
def post_list() -> str:
    # TODO: implement the route to list all posts
    # This route should be private (not public)
    # The route should return a page with the list of all posts from the system
    return render_template('post/list_posts.html', posts=[]) # TODO: posts should contain a list[Post] of all posts from the system

@app.route('/post/list/my')
def post_list_my() -> str:
    # TODO: implement the route to list posts by the authenticated user
    # This route should be private (not public)
    # The route should return a page with the list of posts by the authenticated user
    return render_template('post/list_posts.html', posts=[]) # TODO: posts should contain a list[Post] of posts by the authenticated user

@app.route('/post/<post_id>')
def post_detail(post_id: str) -> str:
    # TODO: implement the route to view a single post
    # This route should be private (not public)
    # The route should return a page with the details of the specified post
    return render_template('post/post_detail.html', post={}) # TODO: post should contain The Post object, with id `post_id``

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)
