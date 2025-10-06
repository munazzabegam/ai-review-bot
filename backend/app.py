from flask import Flask, request, jsonify
from flask_cors import CORS
from textblob import TextBlob
from bs4 import BeautifulSoup
import requests
from transformers import pipeline

app = Flask(__name__)
CORS(app)

# Global cache for reviews
REVIEW_CACHE = []

# Hugging Face QA & summarization
qa_pipeline = pipeline("question-answering", model="distilbert-base-cased-distilled-squad")
summarizer = pipeline("summarization", model="facebook/bart-large-cnn")

@app.route("/analyze_url", methods=["POST"])
def analyze_url():
    global REVIEW_CACHE
    data = request.json
    url = data.get("url", "")
    if not url or "flipkart.com" not in url:
        return jsonify({"error": "Please provide a valid Flipkart product URL"}), 400

    try:
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
        response = requests.get(url, headers=headers)
        soup = BeautifulSoup(response.text, "html.parser")
        
        # Extract reviews (Flipkart uses various classes, adjust if needed)
        reviews = [r.text.strip() for r in soup.select("div.ZmyHeo, div._6K-7Co, div.t-ZTKy")]

        if not reviews:
            return jsonify({"error": "No reviews found"}), 404

        # Sentiment analysis
        sentiments = {"positive": 0, "neutral": 0, "negative": 0}
        total_polarity = 0
        for review in reviews:
            polarity = TextBlob(review).sentiment.polarity
            total_polarity += polarity
            if polarity > 0:
                sentiments["positive"] += 1
            elif polarity < 0:
                sentiments["negative"] += 1
            else:
                sentiments["neutral"] += 1

        avg_polarity = total_polarity / len(reviews)
        REVIEW_CACHE = reviews  # Save reviews for chat assistant

        return jsonify({
            "total_reviews": len(reviews),
            "average_polarity": avg_polarity,
            "summary": sentiments
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/chat", methods=["POST"])
def chat():
    global REVIEW_CACHE
    data = request.json
    question = data.get("question", "").strip()
    if not question:
        return jsonify({"error": "No question provided"}), 400
    if not REVIEW_CACHE:
        return jsonify({"error": "Analyze a product first."}), 400

    context = " ".join(REVIEW_CACHE)
    try:
        answer = qa_pipeline(question=question, context=context)
        if len(context.split()) > 300:
            summary = summarizer(context, max_length=60, min_length=25, do_sample=False)[0]['summary_text']
        else:
            summary = context[:300] + "..."
        return jsonify({
            "question": question,
            "answer": answer["answer"],
            "confidence": answer["score"],
            "summary": summary
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True)
