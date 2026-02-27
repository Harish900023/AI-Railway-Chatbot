import json
import os
import pickle

from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB

# Base directory
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INTENT_FILE = os.path.join(BASE_DIR, "nlp", "intents.json")

# Load intents
with open(INTENT_FILE, "r") as f:
    data = json.load(f)

texts = []
labels = []

for intent in data["intents"]:
    tag = intent["tag"]
    for pattern in intent["patterns"]:
        texts.append(pattern.lower())
        labels.append(tag)

# Convert text to vectors
vectorizer = CountVectorizer()
X = vectorizer.fit_transform(texts)

# Train Naive Bayes model
model = MultinomialNB()
model.fit(X, labels)

# Save trained model
model_path = os.path.join(BASE_DIR, "nlp", "model.pkl")
with open(model_path, "wb") as f:
    pickle.dump((model, vectorizer), f)

print("ML model trained and saved successfully.")
