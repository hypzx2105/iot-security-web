import os
from pubnub.pnconfiguration import PNConfiguration
from pubnub.pubnub import PubNub

def get_pubnub():
    pnconfig = PNConfiguration()
    pnconfig.publish_key = os.getenv("PUBNUB_PUBLISH_KEY")
    pnconfig.subscribe_key = os.getenv("PUBNUB_SUBSCRIBE_KEY")
    pnconfig.secret_key = os.getenv("PUBNUB_SECRET_KEY")  
    pnconfig.uuid = "web-backend"
    return PubNub(pnconfig)
