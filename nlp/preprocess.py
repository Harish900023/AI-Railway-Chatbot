import json
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INTENT_FILE = os.path.join(BASE_DIR, "nlp", "intents.json")

with open(INTENT_FILE, "r") as f:
    intents_data = json.load(f)["intents"]

def detect_intent(user_message):
    user_message = user_message.lower()

    for intent in intents_data:
        for keyword in intent["keywords"]:
            if keyword in user_message:
                return intent["intent"]

    return "unknown"
