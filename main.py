from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
from langchain.chains import SequentialChain
from dotenv import load_dotenv
import os

import warnings
warnings.filterwarnings("ignore", message=".*LangChainDeprecationWarning.*")

load_dotenv()

GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
if not GEMINI_API_KEY:
    raise RuntimeError("GEMINI_API_KEY not found. Set it in your .env or environment.")


llm = ChatGoogleGenerativeAI(temperature=0.7, model="gemini-1.5-pro", api_key=GEMINI_API_KEY)

def Travel_Itinerary_Planner(country, interests, duration):
    
    #Chain 1: Pick a city to visit based on user preference (beach, adventure, history).

    city_prompt = PromptTemplate(
        input_variables=["interests"],
        template="suggest a city to visit based on the following interests: {interests}. in {country}"
    )

    city_chain = LLMChain(llm=llm, prompt=city_prompt, output_key="destination")

    #chain2: Create a detailed travel itinerary for the selected city and duration.
    itenary_prompt = PromptTemplate(
        input_variables=["destination", "duration", "interests"],   
        template="Create a detailed {duration}-day travel itinerary for {destination} focusing on {interests}."
    )

    tarvel_itinerary_chain = LLMChain(llm=llm, prompt=itenary_prompt, output_key="itinerary")

    #chain3: Suggest best time to visit that city.
    time_prompt = PromptTemplate(
        input_variables=["destination"],
        template="What is the best time to visit {destination} and why?"
    )

    time_chain = LLMChain(llm=llm, prompt=time_prompt, output_key="best_time")

    #chain4: Suggest food`s to try in that city.
    food_prompt = PromptTemplate(
        input_variables=["destination"],
        template="Suggest some must-try local foods in {destination}."
    )

    food_chain = LLMChain(llm=llm, prompt=food_prompt, output_key="food_items")

    #chain5: Suggest packing list for that city.
    packing_prompt = PromptTemplate(
        input_variables=["destination", "duration", "best_time"],
        template="Create a packing list for a {duration}-day trip to {destination} during {best_time}."
    )
    
    packing_chain = LLMChain(llm=llm, prompt=packing_prompt, output_key="packing_list")

    overall_chain = SequentialChain(
        chains=[city_chain, tarvel_itinerary_chain, food_chain, time_chain, packing_chain],
        input_variables=["country", "interests", "duration"],              
        output_variables=["destination", "itinerary", "best_time", "food_items", "packing_list"],
        verbose=True
    )
    
    response = overall_chain.invoke({"country":country, "interests": interests, "duration": duration})

    return response

if __name__ == "__main__":
    country = input("Enter the country you want to visit: ")
    interests = input("Enter your interests (e.g., beach, adventure, history): ")
    duration = input("Enter the duration of your trip in days: ")
    itinerary = Travel_Itinerary_Planner(country, interests, duration)
     # Pretty print the output
    print("\n=== Your Travel Plan ===\n")
    for key, value in itinerary.items():
        print(f"--- {key.replace('_', ' ').title()} ---\n{value}\n")