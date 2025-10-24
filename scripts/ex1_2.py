#!/usr/bin/env python3
# ex1_2.py - Structured Outputs (JSON Schema strict) avec Groq (Uniquement sortie JSON)
import os, json, textwrap

# outputs
OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "outputs")
os.makedirs(OUT_DIR, exist_ok=True)
OUT_JSON = os.path.join(OUT_DIR, "ex1_2_output.json")
# OUT_TXT est supprimé pour ne générer que le JSON

# -------------------------
# Utilities
# -------------------------
def get_api_key_from_env_or_dotenv():
    # 1) env
    key = os.environ.get("GROQ_API_KEY")
    if key:
        return key
    # 2) .env fallback (simple parse)
    env_path = os.path.join(os.path.dirname(__file__), "..", ".env")
    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line.startswith("GROQ_API_KEY="):
                    return line.split("=",1)[1].strip().strip('"').strip("'")
    return None

# -------------------------
# Groq call with Structured Output (JSON Schema)
# -------------------------
def call_groq_structured_output(timeout=30):
    """
    Appel Groq pour forcer une sortie JSON conforme au schéma (Exercice 1.2)
    en utilisant l'approche 'Function Calling' (Tools).
    """
    import requests
    key = get_api_key_from_env_or_dotenv()
    if not key:
        raise RuntimeError("GROQ_API_KEY not found")

    # URL et Headers
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json"
    }
    
    # Payload utilisant 'tools' et 'tool_choice' pour le Structured Output (JSON Schema)
    payload = {
        "model": "openai/gpt-oss-120b",
        "messages": [
            {"role":"user", "content":"Extrait le produit, le prix et la devise de la phrase: Apple iPhone 15 à 999 USD. Fournis cette information en utilisant la fonction 'price_extract'."}
        ],
        "temperature": 0.0, # Pour une extraction plus déterministe
        "max_completion_tokens": 512,
        "stream": False,
        # Définition du schéma en tant que 'function' (outil) [cite: 27-42]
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
                            # Devise avec enum pour strictesse
                            "currency": {"type":"string", "enum": ["USD", "EUR", "GBP", "JPY"]}
                        },
                        "required":["product", "price", "currency"],
                        "additionalProperties": False
                    }
                }
            }
        ],
        # Forcer le modèle à utiliser l'outil 'price_extract'
        "tool_choice": {"type": "function", "function": {"name": "price_extract"}}
    }
    
    print(f"Appel Groq à {url} avec le payload suivant:\n{json.dumps(payload, indent=2, ensure_ascii=False)}")

    resp = requests.post(url, headers=headers, json=payload, timeout=timeout)
    try:
        resp.raise_for_status()
    except Exception as e:
        raise RuntimeError("HTTP error: {}\nStatus: {}\nBody: {}".format(e, resp.status_code, resp.text))
        
    return resp.json()

def extract_json_from_response(resp):
    """
    Extrait les arguments JSON de l'appel de fonction 'price_extract'.
    """
    try:
        if isinstance(resp, dict) and "choices" in resp and isinstance(resp["choices"], list):
            for choice in resp["choices"]:
                if isinstance(choice, dict) and "message" in choice:
                    message = choice["message"]
                    # Vérifier si le message contient des tool_calls
                    if isinstance(message, dict) and "tool_calls" in message and isinstance(message["tool_calls"], list):
                        for tool_call in message["tool_calls"]:
                            if tool_call.get("function", {}).get("name") == "price_extract":
                                # Le contenu est une chaîne JSON des arguments
                                args_str = tool_call["function"]["arguments"]
                                # Tente de parser cette chaîne JSON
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

    if key:
        try:
            # 1) Appel Groq
            resp = call_groq_structured_output()
            out["groq_raw_response"] = resp
            
            # 2) Extraction et vérification du JSON
            extracted_json = extract_json_from_response(resp)
            out["groq_extracted_json"] = extracted_json
            
            if extracted_json:
                print(f"\nRésultat extrait:\n  Produit: {extracted_json.get('product')}, Prix: {extracted_json.get('price')}, Devise: {extracted_json.get('currency')}")
            
        except Exception as e:
            out["groq_error"] = str(e)
    else:
        out["groq_available"] = False
        print("GROQ_API_KEY non trouvé — Appel Groq ignoré.")


    # 3) Écriture de la sortie JSON (UNIQUEMENT)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)

    print("Écrit:", OUT_JSON)
    if key:
        print("Appel Groq: tenté (voir sortie JSON).")
    else:
        print("Appel Groq: ignoré (pas de clé).")


if __name__ == "__main__":
    main()
