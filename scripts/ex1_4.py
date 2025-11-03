#!/usr/bin/env python3
import os, json, requests

OUT_JSON = os.path.join(os.path.dirname(__file__), "..", "outputs", "ex1_4_output.json")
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

def call_groq_browser_search():
    key = get_api_key()
    if not key:
        return {"groq_available": False}
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "openai/gpt-oss-120b",
        "messages": [
            {"role": "user", "content": "Résumé en 5 points des actus IA de la semaine dernière."}
        ],
        "tool_choice": "required",
        "tools": [{"type": "browser_search"}],
        "reasoning_effort": "low",
        "stream": False
    }
    resp = requests.post(url, headers=headers, json=payload, timeout=30)
    try:
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        return {"groq_error": str(e), "status": resp.status_code, "body": resp.text}

def main():
    result = call_groq_browser_search()
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print("Écrit:", OUT_JSON)

if __name__ == "__main__":
    main()
