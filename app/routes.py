import os
from datetime import datetime, timedelta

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
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename

from app import db
from app.models import Event, Photo, Device
from app.pubnub_client import get_pubnub

main = Blueprint("main", __name__)

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "gif", "webp"}
DEFAULT_MAX_UPLOAD_MB = 10


def _allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def _upload_folder() -> str:
    return current_app.config.get("UPLOAD_FOLDER") or os.path.join(current_app.root_path, "..", "uploads")


def _upload_token() -> str:
    token = current_app.config.get("UPLOAD_TOKEN")
    if not token:
        raise RuntimeError("UPLOAD_TOKEN is missing from app config")
    return token


def _get_device_or_500() -> Device:
    device_code = current_app.config.get("DEVICE_ID") or os.getenv("DEVICE_ID", "pi01")
    device = Device.query.filter_by(device_code=device_code).first()
    if not device:
        abort(500, "Device not registered in DB (create Device row first)")
    return device


def _user_device_ids():
    return [d.id for d in current_user.devices]


def _require_user_has_devices():
    ids = _user_device_ids()
    if not ids:
        # user exists but has no permissions
        abort(403, "No devices assigned to this account.")
    return ids


@main.route("/")
@login_required
def dashboard():
    device_ids = _user_device_ids()

    recent_events = []
    recent_photos = []
    connected = False
    last_seen_iso = None

    if device_ids:
        recent_events = (
            Event.query.filter(Event.device_id.in_(device_ids))
            .order_by(Event.created_at.desc())
            .limit(20)
            .all()
        )
        recent_photos = (
            Photo.query.filter(Photo.device_id.in_(device_ids))
            .order_by(Photo.created_at.desc())
            .limit(30)
            .all()
        )

        # "Connected" is real: based on last heartbeat in the last 60s
        hb = (
            Event.query.filter(Event.device_id.in_(device_ids), Event.event_type == "device_heartbeat")
            .order_by(Event.created_at.desc())
            .first()
        )
        if hb:
            last_seen_iso = hb.created_at.isoformat()
            connected = hb.created_at >= (datetime.utcnow() - timedelta(seconds=60))

    return render_template(
        "dashboard.html",
        events=recent_events,
        photos=recent_photos,
        connected=connected,
        last_seen=last_seen_iso,
    )


@main.route("/events")
@login_required
def events():
    device_ids = _require_user_has_devices()
    items = Event.query.filter(Event.device_id.in_(device_ids)).order_by(Event.created_at.desc()).all()
    return render_template("events.html", events=items)


@main.route("/photos")
@login_required
def photos():
    device_ids = _require_user_has_devices()
    items = Photo.query.filter(Photo.device_id.in_(device_ids)).order_by(Photo.created_at.desc()).all()
    return render_template("photos.html", photos=items)


@main.route("/uploads/<path:filename>")
@login_required
def uploaded_file(filename):
    # Only allow if photo belongs to user's authorized device(s)
    device_ids = _require_user_has_devices()
    p = Photo.query.filter_by(filename=filename).first()
    if not p or p.device_id not in device_ids:
        abort(404)

    folder = _upload_folder()
    return send_from_directory(folder, filename)


@main.route("/api/upload", methods=["POST"])
def api_upload():
    # Device uploads photo here:
    # Header: X-Upload-Token: <UPLOAD_TOKEN>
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

    device = _get_device_or_500()

    p = Photo(filename=filename, device_id=device.id)
    db.session.add(p)

    e = Event(event_type="photo_uploaded", message=filename, device_id=device.id)
    db.session.add(e)

    db.session.commit()

    return jsonify({"ok": True, "filename": filename})


@main.route("/api/device/heartbeat", methods=["POST"])
def device_heartbeat():
    # Device -> server heartbeat
    token = request.headers.get("X-Upload-Token")
    if token != _upload_token():
        abort(401)

    device = _get_device_or_500()

    e = Event(event_type="device_heartbeat", message=f"device={device.device_code}", device_id=device.id)
    db.session.add(e)
    db.session.commit()

    return jsonify({"ok": True})


@main.route("/api/device/command", methods=["POST"])
@login_required
def send_command():
    device_ids = _require_user_has_devices()

    data = request.get_json(force=True, silent=True) or {}
    cmd = data.get("command")

    if cmd not in ["ARM", "DISARM", "TAKE_PHOTO", "SIREN_ON", "SIREN_OFF"]:
        return jsonify({"ok": False, "error": "Invalid command"}), 400

    # For now: send command to the first allowed device
    d = Device.query.get(device_ids[0])
    channel = f"vigil_cmd_{d.device_code}"

    pubnub = get_pubnub()
    pubnub.publish().channel(channel).message({"command": cmd}).sync()

    # Log command in DB for demo/audit
    e = Event(event_type="command_sent", message=cmd, device_id=d.id)
    db.session.add(e)
    db.session.commit()

    return jsonify({"ok": True, "sent": cmd, "device": d.device_code})


@main.route("/api/events/latest")
@login_required
def api_events_latest():
    device_ids = _require_user_has_devices()
    events = (
        Event.query.filter(Event.device_id.in_(device_ids))
        .order_by(Event.created_at.desc())
        .limit(20)
        .all()
    )
    return jsonify({
        "events": [
            {    
                "id": e.id,
                "event_type": e.event_type,
                "message": e.message,
                "created_at": e.created_at.isoformat(),
            }
            for e in events
        ]
    })
