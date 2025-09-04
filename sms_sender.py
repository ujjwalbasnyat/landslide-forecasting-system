import vonage
from vonage_http_client.auth import Auth
import logging

VONAGE_API_KEY = "97049307"
VONAGE_API_SECRET = "SrBLJ7sB2wFJwto6"
VONAGE_SENDER ="LandslideAI"

# Configure logging
logging.basicConfig(
    filename='sms_alerts.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

auth = Auth(api_key=VONAGE_API_KEY, api_secret=VONAGE_API_SECRET)
client = vonage.Vonage(auth)


def send_sms(to_number: str, message: str):
    response = client.sms.send({
        "from": VONAGE_SENDER,
        "to" : to_number,
        "text" : message,
    })

    status = response["messages"][0]['status']
    if status =='0':
        print(f"SMS sent {to_number}")
    else:
        print(f"failed to send to {to_number}: {response['messages'][0]['error-text']}")
        return False