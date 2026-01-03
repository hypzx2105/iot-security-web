from flask import Blueprint, redirect, url_for
from flask_login import login_user, logout_user, UserMixin
from app import login_manager

auth = Blueprint("auth", __name__)


class User(UserMixin):
    def __init__(self, user_id: str):
        self.id = user_id


USERS = {"1": User("1")}

@login_manager.user_loader
def load_user(user_id: str):
    
    return USERS.get(user_id)

@auth.route("/login")
def login():
    user = USERS["1"]
    login_user(user)
    return redirect(url_for("main.dashboard"))

@auth.route("/logout")
def logout():
    logout_user()
    return redirect(url_for("auth.login"))
