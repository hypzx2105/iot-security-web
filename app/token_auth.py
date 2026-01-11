from functools import wraps
from flask import request, jsonify, g
import jwt as pyjwt

from app.models import User
from app.security import decode_token

def token_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        auth = request.headers.get("Authorization", "")
        if not auth.startswith("Bearer "):
            return jsonify({"ok": False, "error": "Missing Bearer token"}), 401

        token = auth.split(" ", 1)[1].strip()
        try:
            payload = decode_token(token)
            user_id = int(payload.get("sub", "0"))
        except (pyjwt.ExpiredSignatureError, pyjwt.InvalidTokenError, ValueError):
            return jsonify({"ok": False, "error": "Invalid or expired token"}), 401

        user = User.query.get(user_id)
        if not user or not user.is_active:
            return jsonify({"ok": False, "error": "User not found/inactive"}), 401

        g.current_user = user
        return fn(*args, **kwargs)

    return wrapper
