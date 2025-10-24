#!/usr/bin/env python3
import os, json, math, requests

OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "outputs")
os.makedirs(OUT_DIR, exist_ok=True)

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

def call_groq(prompt):
    key = get_api_key()
    if not key:
        return "Clé GROQ absente."
    url = "https://api.groq.com/openai/v1/responses"
    headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
    payload = {"model": "openai/gpt-oss-120b", "input": prompt}
    r = requests.post(url, headers=headers, json=payload, timeout=30)
    if r.status_code != 200:
        return f"Erreur {r.status_code}: {r.text}"
    return r.json()

def main():
    n = 2197
    cube = integer_cube_root(n)
    result = cube + 37*3
    prompt = "Explique pourquoi 2197^(1/3) = 13 et calcule 2197^(1/3) + 37*3 avec les étapes."
    groq_resp = call_groq(prompt)
    out = {"n": n, "cube_root": cube, "result": result, "groq_response": groq_resp}
    out_path = os.path.join(OUT_DIR, "ex1_1_output.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print("Résultat local:", result)
    print("Sortie enregistrée dans:", out_path)

if __name__ == "__main__":
    main()
