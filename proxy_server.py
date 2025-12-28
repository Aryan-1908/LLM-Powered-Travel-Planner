from flask import Flask, request, jsonify
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
from main import Travel_Itinerary_Planner
import os

app = Flask(__name__)

# load_dotenv()
# GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
# if not GEMINI_API_KEY:
#     raise RuntimeError("GEMINI_API_KEY not found. Set it in your .env or environment.")

@app.route("/proxy", methods=["POST"])
def proxy_request():
    
    data = request.json
    country = data.get("country", "")
    interests = data.get("interests", "")
    duration = data.get("duration", "")

    # We can initiate the LLM here
    # so that llm will not be initiated every time in main.py
    # Call LangChain Gemini here
    # llm = ChatGoogleGenerativeAI(temperature=0.7, model="gemini-1.5-pro", api_key=GEMINI_API_KEY)

    itinerary = Travel_Itinerary_Planner(country, interests, duration)

    return jsonify(itinerary)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
