from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_user, logout_user, UserMixin

auth = Blueprint("auth", __name__)

# Usuario dummy por ahora
class User(UserMixin):
    id = 1

@auth.route("/login")
def login():
    user = User()
    login_user(user)
    return redirect(url_for("main.dashboard"))

@auth.route("/logout")
def logout():
    logout_user()
    return redirect(url_for("auth.login"))
