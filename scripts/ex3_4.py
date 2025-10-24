#!/usr/bin/env python3
# ex3_4.py - Qwen 3 - 72B - Long Context/Output
import os, json

# outputs
OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "outputs")
os.makedirs(OUT_DIR, exist_ok=True)
OUT_JSON = os.path.join(OUT_DIR, "ex3_4_output.json")

# -------------------------
# Utilities (Reprise des fonctions)
# -------------------------
def get_api_key_from_env_or_dotenv():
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

def call_groq_api(payload, timeout=60): # Timeout augmenté pour la sortie longue
    import requests
    key = os.environ.get("GROQ_API_KEY")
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
    try:
        if isinstance(resp, dict) and "choices" in resp and isinstance(resp["choices"], list):
            for choice in resp["choices"]:
                if isinstance(choice, dict) and "message" in choice:
                    return choice["message"].get("content")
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
    else:
        # Prompt demandant une sortie longue et détaillée
        prompt = (
            "Rédigez un rapport technique détaillé sur l'impact des Large Language Models (LLMs) "
            "sur le développement logiciel, en incluant des sections sur l'assistance au codage, "
            "la revue de code automatisée et la génération de documentation. "
            "Le rapport doit avoir au moins 5 paragraphes bien étoffés."
        )
        
        payload = {
            "model": "openai/gpt-oss-120b",
            "messages": [{"role":"user", "content": prompt}],
            "temperature": 0.5, # Température modérée pour une réponse créative mais technique
            "stream": False,
            "max_completion_tokens": 1024 # Utilisation d'un grand nombre de tokens
        }

        try:
            print("1/ Appel Groq à openai/gpt-oss-120b pour Long Context/Output...")
            resp = call_groq_api(payload)
            out["raw_response"] = resp
            extracted_content = extract_content(resp)
            out["extracted_content"] = extracted_content
            
            # Afficher un extrait pour vérifier la longueur
            if extracted_content:
                print(f"\nExtrait (premiers 500 caractères):\n{extracted_content[:500]}...")
            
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
