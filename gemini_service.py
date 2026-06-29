import os
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")

genai.configure(api_key=API_KEY)

model = genai.GenerativeModel(MODEL_NAME)


def analyze_sentiment(text: str) -> str:
    prompt = f"""
    صنّف النص التالي إلى واحدة فقط من القيم التالية:
    Positive, Negative, Neutral

    لا تضف أي شرح.

    النص:
    {text}
    """

    response = model.generate_content(prompt)
    return response.text.strip()