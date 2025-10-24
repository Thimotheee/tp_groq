#!/usr/bin/env python3
# ex1_4.py - Outil intégré Browser Search (openai/gpt-oss-120b)
import os, json

# outputs
OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "outputs")
os.makedirs(OUT_DIR, exist_ok=True)
OUT_JSON = os.path.join(OUT_DIR, "ex1_4_output.json")

# -------------------------
# Utilities (Reprise de ex1_3.py)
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

def call_groq_api(payload, timeout=60): # Timeout augmenté pour la recherche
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
        error_info = f"HTTP error: {e}\nStatus: {resp.status_code}\nBody: {resp.text}"
        raise RuntimeError(error_info)
        
    return resp.json()

def extract_content(resp):
    """Extrait le contenu textuel du champ 'content'."""
    try:
        if isinstance(resp, dict) and "choices" in resp and isinstance(resp["choices"], list):
            for choice in resp["choices"]:
                if isinstance(choice, dict) and "message" in choice:
                    message = choice["message"]
                    if isinstance(message, dict) and "content" in message:
                        return message["content"]
    except Exception:
        pass
    return "Extraction Failed or Tool Call Only"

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

    # Prompt
    prompt = "Résumé en 5 points des actus IA de la semaine dernière."
    
    # Payload pour l'appel avec Browser Search forcé [cite: 57-64]
    search_payload = {
        "model": "openai/gpt-oss-120b",
        "messages": [{"role":"user", "content": prompt}],
        "reasoning_effort": "low", # Paramètre spécifique GPT-OSS [cite: 63]
        "stream": False,
        "max_completion_tokens": 512,
        # Forcer l'utilisation de l'outil Browser Search [cite: 61, 62]
        "tool_choice": "required",
        "tools": [{"type":"browser_search"}]
    }

    # Appel Groq avec Browser Search
    try:
        print("1/ Appel Groq avec Browser Search forcé (tool_choice: required)...")
        resp_search = call_groq_api(search_payload)
        
        # Le modèle doit d'abord retourner un appel d'outil (tool_calls) puis la réponse finale
        # Ici on capture la première réponse qui sera l'appel de l'outil.
        out["browser_search_call"] = {
            "raw_response": resp_search,
            "extracted_content": extract_content(resp_search)
        }
        
    except Exception as e:
        out["browser_search_call"] = {"error": str(e)}


    # Écriture de la sortie JSON (UNIQUEMENT)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)

    print("\nÉcrit:", OUT_JSON)
    print("Appel Groq: terminé (voir sortie JSON pour l'appel d'outil).")
    
if __name__ == "__main__":
    main()
