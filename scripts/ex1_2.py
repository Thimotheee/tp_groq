#!/usr/bin/env python3
# ex1_2.py - Structured Outputs (JSON Schema strict) avec Groq (Uniquement sortie JSON)
import os, json, requests

# outputs
OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "outputs")
os.makedirs(OUT_DIR, exist_ok=True)
OUT_JSON = os.path.join(OUT_DIR, "ex1_2_output.json")

# -------------------------
# Utilities
# -------------------------
def get_api_key():
    # 1) env
    key = os.environ.get("GROQ_API_KEY")
    if key:
        return key
    # 2) .env fallback (simple parse)
    env_path = os.path.join(os.path.dirname(__file__), "..", ".env")
    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip().startswith("GROQ_API_KEY="):
                    return line.split("=",1)[1].strip().strip('"').strip("'")
    return None

# -------------------------
# Groq call with Structured Output (JSON Schema)
# -------------------------
def call_groq_json_schema():
    """
    Appel Groq pour forcer une sortie JSON conforme au schéma (Exercice 1.2)
    en utilisant l'approche 'Function Calling' (Tools).
    """
    key = get_api_key()
    if not key:
        return {"groq_available": False}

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
            {"role":"user","content":"Extrait produit, prix, devise: Apple iPhone 15 à 999 USD."}
        ],
        "response_format": {
            "type": "json_schema",
            "json_schema": {
                "name": "price_extract",
                "schema": {
                    "type": "object",
                    "properties": {
                        "product": {"type":"string"},
                        "price": {"type":"number"},
                        "currency": {"type":"string","enum":["USD","EUR","GBP","JPY"]}
                    },
                    "required":["product","price","currency"],
                    "additionalProperties": False
                }
            }
        },
        "stream": False
    }
    
    resp = requests.post(url, headers=headers, json=payload, timeout=30)
    try:
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        return {"groq_error": str(e), "status": resp.status_code, "body": resp.text}

# -------------------------
# Main flow
# -------------------------
def main():
    result = call_groq_json_schema()
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print("Écrit:", OUT_JSON)


if __name__ == "__main__":
    main()
