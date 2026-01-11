from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_user, logout_user, login_required, current_user

from app import db
from app.models import User
from app.security import create_access_token
from app.token_auth import token_required

auth = Blueprint("auth", __name__)

# ---------------- WEB (HTML) ----------------

@auth.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))

    if request.method == "POST":
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""

        user = User.query.filter_by(email=email).first()
        if not user or not user.check_password(password) or not user.is_active:
            flash("Email o contraseña inválidos", "error")
            return render_template("login.html"), 401

        login_user(user)
        return redirect(url_for("main.dashboard"))

    return render_template("login.html")


@auth.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))

    if request.method == "POST":
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""

        if not email or not password or len(password) < 8:
            flash("Email requerido y password mínimo 8 caracteres", "error")
            return render_template("register.html"), 400

        if User.query.filter_by(email=email).first():
            flash("Ese email ya existe", "error")
            return render_template("register.html"), 409

        user = User(email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        login_user(user)
        return redirect(url_for("main.dashboard"))

    return render_template("register.html")


@auth.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("auth.login"))

# ---------------- API (JWT) ----------------

@auth.route("/api/auth/register", methods=["POST"])
def api_register():
    data = request.get_json(force=True, silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not email or not password or len(password) < 8:
        return jsonify({"ok": False, "error": "email required, password min 8 chars"}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({"ok": False, "error": "email already exists"}), 409

    user = User(email=email)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    token = create_access_token(user.id)
    return jsonify({"ok": True, "access_token": token, "user": {"id": user.id, "email": user.email}}), 201


@auth.route("/api/auth/login", methods=["POST"])
def api_login():
    data = request.get_json(force=True, silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password) or not user.is_active:
        return jsonify({"ok": False, "error": "invalid credentials"}), 401

    token = create_access_token(user.id)
    return jsonify({"ok": True, "access_token": token, "user": {"id": user.id, "email": user.email}})


@auth.route("/api/auth/me", methods=["GET"])
@token_required
def api_me():
    from flask import g
    u = g.current_user
    return jsonify({"ok": True, "user": {"id": u.id, "email": u.email}})
