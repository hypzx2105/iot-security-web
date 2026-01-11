import os
from dotenv import load_dotenv

from pubnub.pnconfiguration import PNConfiguration
from pubnub.pubnub import PubNub
from pubnub.models.consumer.v3.channel import Channel

load_dotenv()

PUB_KEY = os.getenv("PUBNUB_PUBLISH_KEY")
SUB_KEY = os.getenv("PUBNUB_SUBSCRIBE_KEY")
SECRET = os.getenv("PUBNUB_SECRET_KEY")
DEVICE_ID = os.getenv("DEVICE_ID", "pi01")

if not (PUB_KEY and SUB_KEY and SECRET):
    raise SystemExit("Missing PUBNUB keys. Need PUBNUB_PUBLISH_KEY, PUBNUB_SUBSCRIBE_KEY, PUBNUB_SECRET_KEY in .env")

cmd_ch = f"vigil_cmd_{DEVICE_ID}"
evt_ch = f"vigil_evt_{DEVICE_ID}"


device_uuid = f"device-{DEVICE_ID}"   
web_uuid = "web-backend"              

pn = PNConfiguration()
pn.publish_key = PUB_KEY
pn.subscribe_key = SUB_KEY
pn.secret_key = SECRET
pn.uuid = "token-generator"

pubnub = PubNub(pn)

TTL_MINUTES = 60 * 24 * 7  


device_channels = [
    Channel.id(cmd_ch).read(),
    Channel.id(evt_ch).write(),
]


web_channels = [
    Channel.id(cmd_ch).write(),
    Channel.id(evt_ch).read(),
]

device_token_env = (
    pubnub.grant_token()
    .ttl(TTL_MINUTES)
    .authorized_uuid(device_uuid)
    .channels(device_channels)
    .sync()
)

web_token_env = (
    pubnub.grant_token()
    .ttl(TTL_MINUTES)
    .authorized_uuid(web_uuid)
    .channels(web_channels)
    .sync()
)

print("\n=== TOKENS (PAM v3) ===")
print("DEVICE_UUID:", device_uuid)
print("DEVICE_TOKEN:", device_token_env.result.token)

print("\nWEB_UUID:", web_uuid)
print("WEB_TOKEN:", web_token_env.result.token)
print("\nPega estos tokens en tus .env (AWS y Pi).\n")

