from flask import Flask, render_template, request, jsonify
from gemini_service import analyze_sentiment

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json()
    text = data.get("text", "")

    if not text:
        return jsonify({"error": "Empty text"}), 400

    result = analyze_sentiment(text)

    return jsonify({
        "sentiment": result
    })