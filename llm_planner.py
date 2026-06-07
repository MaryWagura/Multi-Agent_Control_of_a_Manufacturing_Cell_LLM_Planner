import requests
import json
import re

# --- CONFIGURATION ---
OLLAMA_URL = "http://localhost:11434/api/generate"
# OLLAMA_MODEL = "llama3"  # Change this to whatever model you have pulled!

#switched to this light weight model for faster processing
OLLAMA_MODEL = "phi3"  # Change this to whatever model you have pulled!

SOURCE_1_API = "http://localhost:8001/spawn"
SOURCE_2_API = "http://localhost:8002/spawn"

# --- THE SYSTEM PROMPT ---
# This forces the LLM to act as a strict factory router, not a chatbot.
SYSTEM_PROMPT = """
You are an autonomous factory routing AI. 
Your job is to analyze the user's natural language request and determine which product they want to manufacture.
- If they ask for a basic product, standard product, or explicitly Type 1, respond with EXACTLY: type1
- If they ask for an advanced product, complex product, or explicitly Type 2, respond with EXACTLY: type2
- If you cannot determine what they want, respond with EXACTLY: error

Do NOT include any conversational text, pleasantries, or punctuation. ONLY output the raw keyword.
"""


def process_order(user_input):
    print(f"\n[AI Controller] Analyzing order: '{user_input}'...")

    # 1. Ask Ollama to translate the natural language into a factory code
    payload = {
        "model": OLLAMA_MODEL,
        "prompt": user_input,
        "system": SYSTEM_PROMPT,
        "stream": False,
        "options": {
            "num_predict": 10,  # CRITICAL: Force the AI to stop after 10 tokens!
            "temperature": 0.0  # Force it to be strictly logical, zero creativity
        }
    }

    try:
        response = requests.post(OLLAMA_URL, json=payload)
        response.raise_for_status()

        # Clean up the LLM output just in case it added spaces or periods
        llm_output = response.json().get("response", "").strip().lower()
        llm_output = re.sub(r'[^a-z0-9]', '', llm_output)

        print(f"[AI Controller] LLM decided: {llm_output}")

        # 2. Route the order to the correct physical source station
        if "type1" in llm_output:
            print(f"[AI Controller] Routing to Source 1...")
            dispatch_to_factory(SOURCE_1_API, "type1")  # Hardcode "type1" here so Java doesn't crash
        elif "type2" in llm_output:
            print(f"[AI Controller] Routing to Source 2...")
            dispatch_to_factory(SOURCE_2_API, "type2")  # Hardcode "type2" here
        else:
            print("[AI Controller] Order rejected. The LLM couldn't understand the request.")

    except requests.exceptions.RequestException as e:
        print(f"Error connecting to local Ollama instance: {e}")


def dispatch_to_factory(api_url, part_type):
    try:
        res = requests.post(api_url, data=part_type)
        if res.status_code == 200:
            print(f"[Factory API] SUCCESS: {res.text}")
        else:
            print(f"[Factory API] ERROR: HTTP {res.status_code}")
    except Exception as e:
        print(f"[Factory API] Connection failed: {e}")


# --- THE FACTORY TERMINAL ---
if __name__ == "__main__":
    print("=== AI MANUFACTURING CELL INITIATED ===")
    print("Type 'exit' to quit.\n")

    while True:
        user_input = input("Enter manufacturing order: ")
        if user_input.lower() == 'exit':
            break

        process_order(user_input)