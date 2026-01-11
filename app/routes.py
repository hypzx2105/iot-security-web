import os
from datetime import datetime

from flask import (
    Blueprint,
    abort,
    current_app,
    jsonify,
    redirect,
    render_template,
    request,
    send_from_directory,
    url_for,
)
from flask_login import login_required
from werkzeug.utils import secure_filename

from app import db
from app.models import Event, Photo
from app.pubnub_client import get_pubnub  

main = Blueprint("main", __name__)


ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "gif", "webp"}
DEFAULT_MAX_UPLOAD_MB = 10


def _allowed_file(filename: str) -> bool:
    if "." not in filename:
        return False
    ext = filename.rsplit(".", 1)[1].lower()
    return ext in ALLOWED_EXTENSIONS


def _upload_folder() -> str:
    
    return current_app.config.get("UPLOAD_FOLDER") or os.path.join(current_app.root_path, "..", "uploads")


def _read_token() -> str:
    token = current_app.config.get("READ_TOKEN")
    if not token:
     
        raise RuntimeError("READ_TOKEN is missing from app config (.env / systemd EnvironmentFile)")
    return token


def _upload_token() -> str:
    token = current_app.config.get("UPLOAD_TOKEN")
    if not token:
        raise RuntimeError("UPLOAD_TOKEN is missing from app config (.env / systemd EnvironmentFile)")
    return token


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
    return render_template("photos.html", photos=items, read_token=_read_token())


@main.route("/uploads/<path:filename>")
def uploaded_file(filename):
    token = request.args.get("t")
    if token != _read_token():
        abort(401)

    folder = _upload_folder()
    return send_from_directory(folder, filename)


@main.route("/api/upload", methods=["POST"])
def api_upload():
    """
    Device uploads a real photo here:
    - Header: X-Upload-Token: <UPLOAD_TOKEN>
    - multipart/form-data with field name "file"
    """
    token = request.headers.get("X-Upload-Token")
    if token != _upload_token():
        abort(401)

   
    max_mb = int(current_app.config.get("MAX_UPLOAD_MB", DEFAULT_MAX_UPLOAD_MB))
    request_max = max_mb * 1024 * 1024
    if request.content_length is not None and request.content_length > request_max:
        abort(413, f"File too large (max {max_mb}MB)")

    if "file" not in request.files:
        abort(400, "Missing file field (expected multipart field name 'file')")

    f = request.files["file"]
    if not f.filename:
        abort(400, "Empty filename")

    if not _allowed_file(f.filename):
        abort(400, f"Unsupported file type. Allowed: {sorted(ALLOWED_EXTENSIONS)}")

    safe = secure_filename(f.filename)
    ts = datetime.utcnow().strftime("%Y%m%d_%H%M%S_%f")
    filename = f"{ts}_{safe}"

    folder = _upload_folder()
    os.makedirs(folder, exist_ok=True)

    save_path = os.path.join(folder, filename)
    f.save(save_path)

       
    p = Photo(filename=filename)
    db.session.add(p)

    e = Event(event_type="photo_uploaded", message=filename)
    db.session.add(e)

    db.session.commit()

    return jsonify({"ok": True, "filename": filename})


@main.route("/api/device/command", methods=["POST"])
@login_required
def send_command():
    data = request.get_json(force=True, silent=True) or {}
    cmd = data.get("command")

    if cmd not in ["ARM", "DISARM", "TAKE_PHOTO", "SIREN_ON", "SIREN_OFF"]:
        return jsonify({"ok": False, "error": "Invalid command"}), 400

    device_id = current_app.config.get("DEVICE_ID") or os.getenv("DEVICE_ID", "pi01")
    channel = f"vigil_cmd_{device_id}"

    pubnub = get_pubnub()
    pubnub.publish().channel(channel).message({"command": cmd}).sync()

    return jsonify({"ok": True, "sent": cmd})


@main.route("/api/events/latest")
def api_events_latest():
    events = Event.query.order_by(Event.created_at.desc()).limit(20).all()
    return jsonify({
        "events": [
            {
                "id": e.id,
                "event_type": e.event_type,
                "message": e.message,
                "created_at": e.created_at.isoformat()
            }
            for e in events
        ]
    })
