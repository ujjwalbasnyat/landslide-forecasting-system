from twilio.rest import Client

# Twilio credentials
ACCOUNT_SID = "ACb13611ec3ed9ea1a44f954200f7afd58"
AUTH_TOKEN = "78e87796fbc6553a3912a069cfce1411"
TWILIO_PHONE_NUMBER = "+12543212330"  # Replace with your Twilio number


# Initialize Twilio client
client = Client(ACCOUNT_SID, AUTH_TOKEN)


def send_bulk_sms(numbers: list[str], message: str):
    for number in numbers:
        try:
            if not number.startswith('+'):
                number = '+' + number  # Ensure E.164 format
            response = client.messages.create(
                body=message,
                from_=TWILIO_PHONE_NUMBER,
                to=number
            )
            print(f"✅ SMS sent to {number} | SID: {response.sid}")
        except Exception as e:
            print(f"❌ Failed to send SMS to {number} | Error: {e}")