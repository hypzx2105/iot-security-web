from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, current_app
from flask_login import login_user, logout_user, login_required, current_user

from app import db
from app.models import User, Device
from app.security import create_access_token
from app.token_auth import token_required

auth = Blueprint("auth", __name__)


def _ensure_first_user_admin_and_device(user: User) -> None:
    """
    Student-friendly setup:
    - If this is the first user in the database:
      - make them admin
      - create/find device pi01
      - assign device to them
    """
    try:
        total_users = User.query.count()
    except Exception:
        total_users = None

    if total_users == 1:
        user.is_admin = True

        
        device_code = current_app.config.get("DEVICE_ID") or "pi01"

        device = Device.query.filter_by(device_code=device_code).first()
        if not device:
            device = Device(device_code=device_code, name="My Storage")
            db.session.add(device)
            db.session.commit()

        if device not in user.devices:
            user.devices.append(device)

        db.session.commit()


# ---------------- WEB (HTML) ----------------

@auth.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))

    next_url = request.args.get("next")

    if request.method == "POST":
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""
        next_url = (request.form.get("next") or "").strip() or next_url

        user = User.query.filter_by(email=email).first()

        if not user or not user.check_password(password) or not user.is_active:
            flash("Invalid email or password.", "error")
            return render_template("login.html", next=next_url), 401

        login_user(user)

        
        if next_url and next_url.startswith("/"):
            return redirect(next_url)

        return redirect(url_for("main.dashboard"))

    return render_template("login.html", next=next_url)


@auth.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))

    if request.method == "POST":
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""

        if not email or not password:
            flash("Email and password are required.", "error")
            return render_template("register.html"), 400

        if len(password) < 8:
            flash("Password must be at least 8 characters.", "error")
            return render_template("register.html"), 400

        if User.query.filter_by(email=email).first():
            flash("That email is already registered.", "error")
            return render_template("register.html"), 409

        user = User(email=email)
        user.set_password(password)

        db.session.add(user)
        db.session.commit()

        
        _ensure_first_user_admin_and_device(user)

        
        return redirect(url_for("auth.login"))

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

    
    _ensure_first_user_admin_and_device(user)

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
