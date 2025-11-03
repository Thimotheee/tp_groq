#!/usr/bin/env python3
import os, json, requests

OUT_JSON = os.path.join(os.path.dirname(__file__), "..", "outputs", "ex3_3_output.json")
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

def call_qwen3(payload):
    key = get_api_key()
    if not key:
        return {"groq_available": False}
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json"
    }
    resp = requests.post(url, headers=headers, json=payload, timeout=30)
    try:
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        return {"groq_error": str(e), "status": resp.status_code, "body": resp.text}

def main():
    results = []

    # A) Provoquer l'erreur (raw + JSON mode)
    payload_error = {
        "model": "qwen/qwen3-32b",
        "messages": [{"role":"user","content":"Rends un JSON avec {\"a\":1} après réflexion cachée."}],
        "response_format": {"type":"json_object"},
        "reasoning_format": "raw",
        "stream": False
    }
    resp_error = call_qwen3(payload_error)
    results.append({"test": "raw + json_object", "response": resp_error})

    # B) Correction : passer à "hidden"
    payload_ok = {
        "model": "qwen/qwen3-32b",
        "messages": [{"role":"user","content":"Rends un JSON avec {\"a\":1}."}],
        "response_format": {"type":"json_object"},
        "reasoning_format": "hidden",
        "stream": False
    }
    resp_ok = call_qwen3(payload_ok)
    results.append({"test": "hidden + json_object", "response": resp_ok})

    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print("Écrit:", OUT_JSON)

if __name__ == "__main__":
    main()
