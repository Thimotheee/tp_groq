#!/usr/bin/env python3
import os, json, math, requests

OUT_JSON = os.path.join(os.path.dirname(__file__), "..", "outputs", "ex1_1_output.json")
os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)

def integer_cube_root(n):
    r = round(n ** (1/3))
    for cand in range(max(0, r-2), r+3):
        if cand**3 == n:
            return cand
    return None

def get_api_key():
    key = os.environ.get("GROQ_API_KEY")
    if key:
        return key
    env_path = os.path.join(os.path.dirname(__file__), "..", ".env")
    if os.path.exists(env_path):
        with open(env_path) as f:
            for line in f:
                if line.startswith("GROQ_API_KEY="):
                    return line.split("=",1)[1].strip()
    return None

def call_groq(payload):
    key = get_api_key()
    if not key:
        return "Clé GROQ absente."
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
    try:
        r = requests.post(url, headers=headers, json=payload, timeout=30)
    except Exception as e:
        return f"Erreur réseau: {e}"
    if r.status_code != 200:
        return f"Erreur {r.status_code}: {r.text}"
    try:
        return r.json()
    except Exception:
        return {"raw_text": r.text}

def main():
    n = 2197
    cube = integer_cube_root(n)
    result = cube + 37*3
    prompt = "Résous : 2197^(1/3) + 37*3 ? Explique brièvement."

    reasoning_levels = ["low", "medium", "high"]
    results = []
    for level in reasoning_levels:
        payload = {
            "model": "openai/gpt-oss-120b",
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.6,
            "top_p": 0.95,
            "max_completion_tokens": 512,
            "reasoning_effort": level,
            "stream": False
        }
        groq_resp = call_groq(payload)
        results.append({
            "reasoning_effort": level,
            "cube_root": cube,
            "multiplication": 37*3,
            "result": result,
            "groq_response": groq_resp
        })

    out = {
        "question": prompt,
        "results": results
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print("Écrit:", OUT_JSON)

if __name__ == "__main__":
    main()
