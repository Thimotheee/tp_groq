#!/usr/bin/env python3
# ex1_3.py - Mode JSON simple vs Texte (openai/gpt-oss-120b)
import os, json

# outputs
OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "outputs")
os.makedirs(OUT_DIR, exist_ok=True)
OUT_JSON = os.path.join(OUT_DIR, "ex1_3_output.json")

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

def call_groq_api(payload, timeout=30):
    """Minimal Groq call using requests."""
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
        # Inclure le corps de la réponse en cas d'erreur HTTP pour le diagnostic
        error_info = f"HTTP error: {e}\nStatus: {resp.status_code}\nBody: {resp.text}"
        raise RuntimeError(error_info)
        
    return resp.json()

def extract_content(resp):
    """Extrait le contenu textuel ou l'objet JSON du champ 'content'."""
    try:
        if isinstance(resp, dict) and "choices" in resp and isinstance(resp["choices"], list):
            for choice in resp["choices"]:
                if isinstance(choice, dict) and "message" in choice:
                    message = choice["message"]
                    if isinstance(message, dict) and "content" in message:
                        content = message["content"]
                        # Tente de parser le contenu en JSON si possible
                        if content and content.strip().startswith('{'):
                            try:
                                return json.loads(content)
                            except json.JSONDecodeError:
                                pass # Retourne la chaîne si ce n'est pas un JSON valide
                        return content
    except Exception:
        pass
    return "Extraction Failed"

# -------------------------
# Main flow
# -------------------------
def main():
    out = {}
    key = get_api_key_from_env_or_dotenv()

    if not key:
        out["groq_available"] = False
        print("GROQ_API_KEY non trouvé — Appel Groq ignoré.")
        # Écriture de la sortie JSON (même si vide)
        with open(OUT_JSON, "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, indent=2)
        print("Écrit:", OUT_JSON)
        return

    # Prompt pour les deux appels
    prompt = "Donne un objet JSON avec {\"city\",\"lat\",\"lon\"} pour Paris."
    base_payload = {
        "model": "openai/gpt-oss-120b",
        "messages": [{"role":"user", "content": prompt}],
        "temperature": 0.0,
        "stream": False,
        "max_completion_tokens": 128
    }

    # 1. Mode JSON Object (garantit la validité syntaxique) [cite: 51]
    json_payload = base_payload.copy()
    json_payload["response_format"] = {"type":"json_object"}
    
    try:
        print("1/ Appel Groq en mode JSON Object...")
        resp_json = call_groq_api(json_payload)
        out["json_object_mode"] = {
            "raw_response": resp_json,
            "extracted_content": extract_content(resp_json)
        }
    except Exception as e:
        out["json_object_mode"] = {"error": str(e)}

    # 2. Mode Texte Libre (sans response_format) [cite: 51]
    text_payload = base_payload.copy()
    
    try:
        print("2/ Appel Groq en mode Texte Libre...")
        resp_text = call_groq_api(text_payload)
        out["text_mode"] = {
            "raw_response": resp_text,
            "extracted_content": extract_content(resp_text)
        }
    except Exception as e:
        out["text_mode"] = {"error": str(e)}

    # Écriture de la sortie JSON (UNIQUEMENT)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)

    print("\nÉcrit:", OUT_JSON)
    print("Appels Groq: terminés (voir sortie JSON).")

if __name__ == "__main__":
    main()
