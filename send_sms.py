from twilio.rest import Client
from dotenv import load_dotenv
import os


account_id = os.getenv("ACCOUNT_SID")
auth_token = os.getenv('AUTH_TOKEN')
twilio_phone_number = os.getenv('TWILIO_PHONE_NUMBER')

# Initialize Twilio client
client = Client(account_id, auth_token)


def send_bulk_sms(numbers: list[str], message: str):
    for number in numbers:
        try:
            if not number.startswith('+'):
                number = '+' + number  # Ensure E.164 format
            response = client.messages.create(
                body=message,
                from_=twilio_phone_number,
                to=number
            )
            print(f"✅ SMS sent to {number} | SID: {response.sid}")
        except Exception as e:
            print(f"❌ Failed to send SMS to {number} | Error: {e}")