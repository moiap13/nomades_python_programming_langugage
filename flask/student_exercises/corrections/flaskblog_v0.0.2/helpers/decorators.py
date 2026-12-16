from functools import wraps

from flask import flash, redirect, session, url_for


def authenticated(f):
    @wraps(f)
    def inner(*args, **kwargs):
        if not session.get("loggedin", False):
            flash("Please login first", "warning")
            return redirect(url_for("login.login"))

        return f(*args, **kwargs)

    return inner
