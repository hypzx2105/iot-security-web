import os
import time
from datetime import datetime

from dotenv import load_dotenv

from app import create_app, db
from app.models import Event, Device
from app.pubnub_listener import format_message
from app.pubnub_client import get_pubnub

from pubnub.callbacks import SubscribeCallback

load_dotenv()

DEVICE_ID = os.getenv("DEVICE_ID", "pi01")
EVT_CH = f"vigil_evt_{DEVICE_ID}"


class EventListener(SubscribeCallback):
    def status(self, pubnub, status):
        
        if status.is_error():
            print("PubNub status error:", status)

    def message(self, pubnub, message):
        m = message.message  
        

        event_type = (m.get("event") or "unknown")[:50]
        device_id = m.get("device_id", DEVICE_ID)
        payload = m.get("payload") or {}
        ts = m.get("ts")

        msg_text = format_message(device_id, payload)

        
        created_at = None
        if isinstance(ts, str):
            try:
                created_at = datetime.fromisoformat(ts.replace("Z", "+00:00"))
            except Exception:
                created_at = None

        with app.app_context():
            device = Device.query.filter_by(device_code=device_id).first()
            if not device:
                print("Unknown device, event skipped:", device_id)
                return
            e = Event(event_type=event_type, message=msg_text, device_id=device.id)
            if created_at:
                e.created_at = created_at
            db.session.add(e)
            db.session.commit()

        print("Saved event:", event_type, msg_text)


def main():
    pubnub = get_pubnub()
    pubnub.add_listener(EventListener())
    pubnub.subscribe().channels([EVT_CH]).execute()

    print("Listener online.")
    print("Subscribing:", EVT_CH)

    
    while True:
        time.sleep(60)


if __name__ == "__main__":
    app = create_app()
    main()
