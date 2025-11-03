#!/usr/bin/env python3
import os, json, requests

OUT_JSON = os.path.join(os.path.dirname(__file__), "..", "outputs", "ex3_1_output.json")
os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)

def get_api_key():
    key = os.environ.get("GROQ_API_KEY")
    if key:
        return key
    env_path = os.path.join(os.path.dirname(__file__), "..", ".env")
    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip().startswith("GROQ_API_KEY="):
                    return line.split("=",1)[1].strip().strip('"').strip("'")
    return None

def call_qwen3(reasoning_format):
    key = get_api_key()
    if not key:
        return {"groq_available": False}
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "qwen/qwen3-32b",
        "messages": [
            {"role": "user", "content": "Quel est l'événement fondateur de l'IA, et quel type de technologie a provoqué le boom après 2010? Résumez en deux phrases."}
        ],
        "reasoning_format": reasoning_format,
        "stream": False
    }
    resp = requests.post(url, headers=headers, json=payload, timeout=30)
    try:
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        return {"groq_error": str(e), "status": resp.status_code, "body": resp.text}

def main():
    results = []
    for fmt in ["raw", "parsed", "hidden"]:
        resp = call_qwen3(fmt)
        results.append({"reasoning_format": fmt, "response": resp})
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print("Écrit:", OUT_JSON)

if __name__ == "__main__":
    main()
