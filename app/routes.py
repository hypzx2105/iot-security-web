from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required
from app import db
from app.models import Event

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
