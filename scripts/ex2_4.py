#!/usr/bin/env python3
# ex2_4.py - Qwen 3 - 32B - MCP Fetch (Browser Search)
import os, json

# outputs
OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "outputs")
os.makedirs(OUT_DIR, exist_ok=True)
OUT_JSON = os.path.join(OUT_DIR, "ex2_4_output.json")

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

def call_groq_api(payload, timeout=60): # Timeout augmenté pour la recherche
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

def extract_tool_calls(resp):
    """Extrait la liste des appels d'outils (tool_calls) s'ils existent."""
    try:
        if isinstance(resp, dict) and "choices" in resp and isinstance(resp["choices"], list):
            for choice in resp["choices"]:
                if isinstance(choice, dict) and "message" in choice:
                    message = choice["message"]
                    if isinstance(message, dict) and "tool_calls" in message:
                        return message["tool_calls"]
    except Exception:
        pass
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
        # Prompt pour forcer la lecture de la page web
        url_to_fetch = "https://meteofrance.mq/fr"
        prompt = f"Utilise la fonction de recherche web pour lire et résumer le contenu de la page d'accueil de {url_to_fetch}."
        
        # Payload pour forcer l'outil browser_search
        payload = {
            "model": "openai/gpt-oss-120b",
            "messages": [{"role":"user", "content": prompt}],
            "temperature": 0.0,
            "stream": False,
            "max_completion_tokens": 512,
            # Déclaration de l'outil Browser Search
            "tools": [{"type":"browser_search"}],
            # Forcer l'outil (nécessite le paramètre "required" ou l'appel de fonction)
            # Nous utilisons tool_choice: required pour le Qwen model
            "tool_choice": "required" 
        }

        try:
            print("1/ Appel Groq à openai/gpt-oss-120b...")
            resp = call_groq_api(payload)
            out["raw_response"] = resp
            
            tool_calls = extract_tool_calls(resp)
            
            if tool_calls:
                print(f"\nAppel d'outil détecté: {tool_calls[0].get('function', {}).get('name')}")
                # Dans le cas d'un outil de recherche, le modèle renvoie d'abord l'appel d'outil.
                # Il faudrait un second appel avec le résultat de l'outil, mais pour l'exercice,
                # on s'arrête à la démonstration de l'appel d'outil.
                out["tool_call_detected"] = tool_calls[0].get('function', {})
            else:
                 print("\nAucun appel d'outil détecté dans la première réponse (vérifier la sortie brute).")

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
