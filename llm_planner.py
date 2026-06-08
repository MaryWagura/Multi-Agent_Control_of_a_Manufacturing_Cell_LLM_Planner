import requests
import json

# --- CONFIGURATION ---
OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "phi3"  # Or "llama3", whichever you are using

SOURCE_1_API = "http://localhost:8001/spawn"
SOURCE_2_API = "http://localhost:8002/spawn"

# --- THE SYSTEM PROMPT (UPDATED FOR JSON) ---
SYSTEM_PROMPT = """
You are an autonomous factory routing AI. 
Analyze the user's natural language request and determine which product they want.
- Basic, standard, or Type 1 products map to: type1
- Advanced, complex, or Type 2 products map to: type2
- Unrelated or confusing requests map to: error

You MUST output your decision as a valid JSON object using this exact schema:
{
    "order_type": "type1"
}
Do not include any other text or markdown.
"""


def process_order(user_input):
    print(f"\n[AI Controller] Analyzing order: '{user_input}'...")

    # 1. Ask Ollama to translate the language into JSON
    payload = {
        "model": OLLAMA_MODEL,
        "prompt": user_input,
        "system": SYSTEM_PROMPT,
        "stream": False,
        "format": "json",  # CRITICAL: Forces Ollama to lock into JSON mode
        "options": {
            "temperature": 0.0
        }
    }

    try:
        response = requests.post(OLLAMA_URL, json=payload)
        response.raise_for_status()

        # 2. Extract and parse the structured JSON!
        raw_output = response.json().get("response", "").strip()
        print(f"[AI Controller] Raw LLM JSON Output: {raw_output}")

        try:
            structured_data = json.loads(raw_output)
            part_type = structured_data.get("order_type", "error")
        except json.JSONDecodeError:
            print("[AI Controller] Error: LLM failed to produce valid JSON.")
            part_type = "error"

        # 3. Route the order based on the structured data
        if part_type == "type1":
            print(f"[AI Controller] Routing to Source 1...")
            dispatch_to_factory(SOURCE_1_API, "type1")
        elif part_type == "type2":
            print(f"[AI Controller] Routing to Source 2...")
            dispatch_to_factory(SOURCE_2_API, "type2")
        else:
            print("[AI Controller] Order rejected. Invalid order type in JSON.")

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
    print("=== AI MANUFACTURING CELL INITIATED (JSON MODE) ===")
    print("Type 'exit' to quit.\n")

    while True:
        user_input = input("Enter manufacturing order: ")
        if user_input.lower() == 'exit':
            break

        process_order(user_input)