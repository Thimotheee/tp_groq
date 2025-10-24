#!/usr/bin/env python3
# ex3_1.py - Mixtral 8x7B - RAG/Long Context (4-bit quantization)
import os, json

# outputs
OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "outputs")
os.makedirs(OUT_DIR, exist_ok=True)
OUT_JSON = os.path.join(OUT_DIR, "ex3_1_output.json")

# -------------------------
# Utilities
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

def call_groq_api(payload, timeout=30):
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
        # Prompt long simulant un document ou une entrée RAG
        prompt = (
            "L'histoire de l'intelligence artificielle (IA) remonte aux années 1950. "
            "Le terme a été inventé par John McCarthy lors de la conférence de Dartmouth en 1956. "
            "Les premières recherches se sont concentrées sur les problèmes résolubles par des méthodes symboliques. "
            "La première 'AI Winter' (hiver de l'IA) a eu lieu dans les années 1970 en raison du manque de progrès et de financement. "
            "Une deuxième période d'enthousiasme, axée sur les systèmes experts, a été suivie d'une autre AI Winter dans les années 1980 et 1990. "
            "Le véritable boom a commencé après 2010 avec l'essor du 'Deep Learning' et la disponibilité de grandes quantités de données et de puissance de calcul (GPUs). "
            "Les réseaux de neurones sont redevenus populaires. Quel est l'événement fondateur de l'IA, et quel type de technologie a provoqué le boom après 2010? Résumez en deux phrases."
        )
        
        payload = {
            "model": "openai/gpt-oss-120b", # Utilisation du Mixtral fast pour simuler l'efficacité
            "messages": [{"role":"user", "content": prompt}],
            "temperature": 0.1,
            "stream": False,
            "max_completion_tokens": 128
        }

        try:
            print("1/ Appel Groq à openai/gpt-oss-120b...")
            resp = call_groq_api(payload)
            out["raw_response"] = resp
            out["extracted_content"] = extract_content(resp)
            
            print(f"\nExtrait de la réponse:\n{out['extracted_content']}")
            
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
