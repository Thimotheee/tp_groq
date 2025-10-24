#!/usr/bin/env python3
# ex2_1.py - Llama 3 - 70B - Simple Reasoning
import os, json

# outputs
OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "outputs")
os.makedirs(OUT_DIR, exist_ok=True)
OUT_JSON = os.path.join(OUT_DIR, "ex2_1_output.json")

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
        # Prompt de calcul/raisonnement
        prompt = "Résous 2197^(1/3) + 37*3 et explique les étapes de calcul."
        
        payload = {
            "model": "openai/gpt-oss-120b",
            "messages": [{"role":"user", "content": prompt}],
            "temperature": 0.1,
            "stream": False,
            "max_completion_tokens": 512
        }

        try:
            print("1/ Appel Groq à openai/gpt-oss-120b...")
            resp = call_groq_api(payload)
            out["raw_response"] = resp
            out["extracted_content"] = extract_content(resp)
            
            print(f"\nExtrait de la réponse:\n{out['extracted_content'][:100]}...")
            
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
