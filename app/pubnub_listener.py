import threading
from flask import current_app

from pubnub.callbacks import SubscribeCallback
from pubnub.enums import PNStatusCategory

from app import db
from app.models import Event, Device
from app.pubnub_client import get_pubnub


def format_message(device_code, payload):
    # {"sensor": "PIR GPIO17"} -> "sensor: PIR GPIO17 (pi01)"
    if isinstance(payload, dict) and payload:
        details = ", ".join(f"{k}: {v}" for k, v in payload.items())
        return f"{details} ({device_code})"[:255]
    return device_code


class EventListener(SubscribeCallback):
    def __init__(self, app):
        super().__init__()
        self.app = app

    def message(self, pubnub, message):
        # this runs on the PubNub thread, so it needs its own app context
        with self.app.app_context():
            try:
                m = message.message or {}
                event_type = (m.get("event") or "unknown")[:50]
                device_code = m.get("device_id") or self.app.config.get("DEVICE_ID", "pi01")

                device = Device.query.filter_by(device_code=device_code).first()
                if not device:
                    return

                e = Event(
                    event_type=event_type,
                    message=format_message(device_code, m.get("payload")),
                    device_id=device.id,
                )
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

            pubnub.add_listener(EventListener(app))
            pubnub.subscribe().channels([evt_channel]).execute()

    threading.Thread(target=_run, daemon=True).start()
