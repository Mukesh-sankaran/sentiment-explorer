from flask import Flask, request, jsonify
from transformers import pipeline

app = Flask(__name__)

# Use a better pre-trained model
sentiment_analyzer = pipeline(
    "sentiment-analysis",
    model="finiteautomata/bertweet-base-sentiment-analysis"
)

@app.route("/")
def home():
    return jsonify({"message": "Welcome to the Sentiment API!"})

@app.route("/predict", methods=["POST"])
def predict():
    data = request.get_json()
    if not data or "text" not in data:
        return jsonify({"error": "Missing 'text' field"}), 400

    text = data["text"]
    result = sentiment_analyzer(text)[0]

    # normalize label names
    label = result["label"].upper()
    if label in ["POS", "POSITIVE"]:
        label = "POSITIVE"
    elif label in ["NEG", "NEGATIVE"]:
        label = "NEGATIVE"
    else:
        label = "NEUTRAL"

    return jsonify({
        "text": text,
        "label": label,
        "confidence": round(result["score"] * 100, 2)
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
