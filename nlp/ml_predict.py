import os
import pickle

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(BASE_DIR, "nlp", "model.pkl")

# Load model and vectorizer once
with open(MODEL_PATH, "rb") as f:
    model, vectorizer = pickle.load(f)

def predict_intent(text):
    text = text.lower()
    X = vectorizer.transform([text])
    prediction = model.predict(X)[0]
    return prediction
