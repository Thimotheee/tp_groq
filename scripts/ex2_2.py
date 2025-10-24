#!/usr/bin/env python3
# ex2_2.py - Llama 3 - 70B - Structured Output (JSON Schema)
import os, json

# outputs
OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "outputs")
os.makedirs(OUT_DIR, exist_ok=True)
OUT_JSON = os.path.join(OUT_DIR, "ex2_2_output.json")

# -------------------------
# Utilities
# -------------------------
def get_api_key_from_env_or_dotenv():
    # Reprise de ex2_1
    key = os.environ.get("GROQ_API_KEY")
    if key:
        return key
    env_path = os.path.join(os.path.dirname(__file__), "..", ".env")
    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line.startswith("GROQ_API_KEY="):
                    return line.split("=",1)[1].strip().strip('"').strip("'")
    return None

def call_groq_api(payload, timeout=30):
    # Reprise de ex2_1
    import requests
    key = get_api_key_from_env_or_dotenv()
    if not key:
        raise RuntimeError("GROQ_API_KEY not found")

    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json"
    }
    
    resp = requests.post(url, headers=headers, json=payload, timeout=timeout)
    try:
        resp.raise_for_status()
    except Exception as e:
        error_info = f"HTTP error: {e}\nStatus: {resp.status_code}\nBody: {resp.text}"
        raise RuntimeError(error_info)
        
    return resp.json()

def extract_tool_arguments(resp, tool_name="price_extract"):
    """Extrait les arguments JSON de l'appel de fonction."""
    try:
        if isinstance(resp, dict) and "choices" in resp and isinstance(resp["choices"], list):
            for choice in resp["choices"]:
                if isinstance(choice, dict) and "message" in choice:
                    message = choice["message"]
                    if isinstance(message, dict) and "tool_calls" in message and isinstance(message["tool_calls"], list):
                        for tool_call in message["tool_calls"]:
                            if tool_call.get("function", {}).get("name") == tool_name:
                                args_str = tool_call["function"]["arguments"]
                                return json.loads(args_str)
    except json.JSONDecodeError as e:
        print(f"Erreur de décodage JSON dans les arguments de la fonction: {e}")
    except Exception as e:
        print(f"Erreur inattendue lors de l'extraction: {e}")
        
    return None

# -------------------------
# Main flow
# -------------------------
def main():
    out = {}
    key = get_api_key_from_env_or_dotenv()

    if not key:
        out["groq_available"] = False
        print("GROQ_API_KEY non trouvé — Appel Groq ignoré.")
    else:
        # Prompt et Payload pour Structured Output (Function Calling)
        prompt = "Extrait le produit, le prix et la devise de la phrase: Google Pixel 8 Pro à 899 EUR. Utilise la fonction 'price_extract'."
        
        payload = {
            "model": "openai/gpt-oss-120b",
            "messages": [{"role":"user", "content": prompt}],
            "temperature": 0.0,
            "stream": False,
            "max_completion_tokens": 512,
            "tools": [
                {
                    "type": "function",
                    "function": {
                        "name": "price_extract",
                        "description": "Extrait le produit, le prix et la devise à partir d'une description.",
                        "parameters": {
                            "type": "object",
                            "properties": {
                                "product": {"type":"string"},
                                "price": {"type":"number"},
                                "currency": {"type":"string", "enum": ["USD", "EUR", "GBP", "JPY"]}
                            },
                            "required":["product", "price", "currency"],
                            "additionalProperties": False
                        }
                    }
                }
            ],
            "tool_choice": {"type": "function", "function": {"name": "price_extract"}}
        }

        try:
            print("1/ Appel Groq à openai/gpt-oss-120b...")
            resp = call_groq_api(payload)
            out["raw_response"] = resp
            
            extracted_json = extract_tool_arguments(resp)
            out["extracted_json"] = extracted_json
            
            if extracted_json:
                print(f"\nRésultat extrait:\n  Produit: {extracted_json.get('product')}, Prix: {extracted_json.get('price')}, Devise: {extracted_json.get('currency')}")
            else:
                 print("\nÉchec de l'extraction JSON (vérifier le tool_call dans la sortie brute).")

        except Exception as e:
            out["error"] = str(e)

    # Écriture de la sortie JSON (UNIQUEMENT)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)

    print("\nÉcrit:", OUT_JSON)
    if key:
        print("Appel Groq: terminé.")

if __name__ == "__main__":
    main()
