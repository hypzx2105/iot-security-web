import os
from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required
from app import db
from app.models import Event
from flask import current_app, send_from_directory
from app.models import Event, Photo
from flask import request, abort
from werkzeug.utils import secure_filename
from datetime import datetime


main = Blueprint("main", __name__)

@main.route("/")
@login_required
def dashboard():
    return render_template("dashboard.html")

@main.route("/events")
@login_required
def events():
    items = Event.query.order_by(Event.created_at.desc()).all()
    return render_template("events.html", events=items)

@main.route("/events/test")
@login_required
def events_test():
    e = Event(event_type="test", message="Test event created from web")
    db.session.add(e)
    db.session.commit()
    return redirect(url_for("main.events"))

@main.route("/photos")
@login_required
def photos():
    items = Photo.query.order_by(Photo.created_at.desc()).all()
    return render_template("photos.html", photos=items, read_token=current_app.config["READ_TOKEN"])

@main.route("/uploads/<path:filename>")
def uploaded_file(filename):
    token = request.args.get("t")
    if token != current_app.config["READ_TOKEN"]:
        abort(401)

    folder = current_app.config["UPLOAD_FOLDER"]
    return send_from_directory(folder, filename)

@main.route("/api/upload", methods=["POST"])
def api_upload():
   
    token = request.headers.get("X-Upload-Token")
    if token != current_app.config["UPLOAD_TOKEN"]:
        abort(401)

    if "file" not in request.files:
        abort(400, "Missing file")

    f = request.files["file"]
    if f.filename == "":
        abort(400, "Empty filename")

    
    safe = secure_filename(f.filename)
    ts = datetime.utcnow().strftime("%Y%m%d_%H%M%S_%f")
    filename = f"{ts}_{safe}"

    folder = current_app.config["UPLOAD_FOLDER"]
    os.makedirs(folder, exist_ok=True)
    save_path = os.path.join(folder, filename)
    f.save(save_path)


    p = Photo(filename=filename)
    db.session.add(p)
    db.session.commit()

   
    e = Event(event_type="photo_uploaded", message=filename)
    db.session.add(e)
    db.session.commit()

    return {"ok": True, "filename": filename}