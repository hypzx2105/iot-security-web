import threading
from flask import current_app

from pubnub.callbacks import SubscribeCallback
from pubnub.enums import PNStatusCategory

from app import db
from app.models import Event
from app.pubnub_client import get_pubnub


class EventListener(SubscribeCallback):
    def message(self, pubnub, message):
        try:
            m = message.message or {}
            event_type = m.get("event", "unknown")
            device_id = m.get("device_id", "unknown")
            payload = m.get("payload", {})

            msg = f"{device_id}: {event_type} | {payload}"

            e = Event(event_type=event_type, message=msg)
            db.session.add(e)
            db.session.commit()
        except Exception:
            db.session.rollback()

    def status(self, pubnub, status):
        if status.category in (
            PNStatusCategory.PNUnexpectedDisconnectCategory,
            PNStatusCategory.PNTimeoutCategory,
        ):
            pass


def start_pubnub_listener(app):
    def _run():
        with app.app_context():
            pubnub = get_pubnub()
            device_id = current_app.config.get("DEVICE_ID", "pi01")
            evt_channel = f"vigil_evt_{device_id}"

            pubnub.add_listener(EventListener())
            pubnub.subscribe().channels([evt_channel]).execute()

    threading.Thread(target=_run, daemon=True).start()
