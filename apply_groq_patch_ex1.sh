#!/usr/bin/env bash
set -euo pipefail
ROOT="$(pwd)"
SCRIPTS="$ROOT/scripts"
OUT="$ROOT/outputs"

echo "1) Installing Python deps (requests, python-dotenv)..."
python3 -m pip install --user --upgrade pip >/dev/null 2>&1 || true
python3 -m pip install --user requests python-dotenv >/dev/null 2>&1 || true

echo "2) Backing up ex1 scripts..."
for f in ex1_1.py ex1_2.py ex1_3.py ex1_4.py; do
  if [ -f "$SCRIPTS/$f" ]; then
    cp -n "$SCRIPTS/$f" "$SCRIPTS/${f}.bak" || true
    echo "  backed up $f -> ${f}.bak"
  else
    echo "  WARNING: $SCRIPTS/$f not found"
  fi
done

echo "3) Injecting Groq call helper into each ex1 script and replacing simulated part."
# Common header to insert near top of file (after imports)
read -r -d '' GROQ_HELPER <<'PY'
# --- GROQ helper (injected) ---
# Uses environment variable GROQ_API_KEY or .env file via python-dotenv
import os
try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    # if python-dotenv not installed, ignore; we rely on env var
    pass
import requests, json

def call_groq(payload, timeout=30):
    key = os.environ.get("GROQ_API_KEY")
    if not key:
        raise RuntimeError("GROQ_API_KEY introuvable. exporte-la ou crée un .env avec GROQ_API_KEY.")
    url = "https://api.groq.com/openai/v1/responses"
    headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
    resp = requests.post(url, headers=headers, json=payload, timeout=timeout)
    try:
        resp.raise_for_status()
    except Exception as e:
        # attach response body for debugging
        raise RuntimeError(f"Requête Groq échouée: {e}\\nStatus:{resp.status_code}\\nBody:{resp.text}")
    return resp.json()
# --- end helper ---
PY

# For each ex1 script perform safe replacement of the 'simulated' return by a real call.
# We'll replace the block that defines the 'simulated' variable for each script with API call logic.
# Pattern matching is simple: find "simulated =" and replace following list/dict until "return"
for f in ex1_1.py ex1_2.py ex1_3.py ex1_4.py; do
  src="$SCRIPTS/$f"
  if [ ! -f "$src" ]; then
    echo "  skip $f (not found)"
    continue
  fi

  # insert helper after the file's imports (after first blank line following imports)
  # Simpler: append helper at top after first line
  tmp="$(mktemp)"
  awk -v helper="$GROQ_HELPER" 'NR==1{print; print helper; next} {print}' "$src" > "$tmp"

  # Now handle replacement for ex1_4 (ex1_1-3 mostly local compute but we'll standardize ex1_4 which had a 'simulated' list)
  if [[ "$f" == "ex1_4.py" ]]; then
    # Replace the simulated list with a Groq call that posts the payload and writes the response to outputs
    # We look for the line 'simulated = [' and replace until the next 'return' with a try/except call_groq
    python3 - <<'PY' "$tmp" "$OUT/$f" "$SCRIPTS/$f"
import sys, re, pathlib
tmp = pathlib.Path(sys.argv[1]).read_text()
outpath = pathlib.Path(sys.argv[2])
origpath = pathlib.Path(sys.argv[3])
# find 'simulated' assignment and the subsequent 'return {"payload": payload, "simulated_summary_points": simulated}' pattern
pattern = re.compile(r"simulated\s*=\s*\[.*?\]\s*return\s+\{", re.DOTALL)
if pattern.search(tmp):
    replacement = (
        "try:\n"
        "    resp = call_groq({\n"
        "        \"model\": \"openai/gpt-oss-20b\",\n"
        "        \"input\": \"Résumé en 5 points des actus IA de la semaine dernière.\"\n"
        "    })\n"
        "    # extract best-effort content (structure varies): try several common locations\n"
        "    simulated_summary_points = None\n"
        "    # Groq 'responses' often contains 'output' or 'generations' - adapt if needed\n"
        "    if isinstance(resp, dict):\n"
        "        # try nested heuristics\n"
        "        if 'output' in resp and isinstance(resp['output'], list):\n"
        "            simulated_summary_points = [str(item) for item in resp['output']]\n"
        "        elif 'choices' in resp and isinstance(resp['choices'], list):\n"
        "            simulated_summary_points = [c.get('text') or c.get('message') or str(c) for c in resp['choices']]\n"
        "        else:\n"
        "            # fallback: save full response as single item\n"
        "            simulated_summary_points = [json.dumps(resp, ensure_ascii=False)[:800]]\n"
        "    else:\n"
        "        simulated_summary_points = [str(resp)]\n"
        "except Exception as e:\n"
        "    simulated_summary_points = [f'Erreur API: {e}']\n\n"
        "    return {\"payload\": payload, \"simulated_summary_points\": simulated_summary_points}\n\n"
        "return {\"payload\": payload, \"simulated_summary_points\": simulated}\n"
    )
    new = pattern.sub(replacement, tmp, count=1)
    origpath.write_text(new, encoding='utf-8')
    print('Patched', origpath)
else:
    print('No pattern for simulated list found in', origpath)
PY
    rm "$tmp"
    continue
  fi

  # For other ex1 scripts (ex1_1, ex1_2, ex1_3):
  # If they contain 'simulated' or 'variants' we leave computation local (no external call needed)
  # But to demonstrate usage we will append a small sample function 'call_groq_for_info' at bottom
  # that shows how to call Groq with a short prompt; we won't change core logic.
  # Append a helper usage example to the end of the script.
  cat "$tmp" > "$src"
  cat >> "$src" <<'PY'

# --- Example: how to call Groq from this script to get an explanation (not used by default) ---
def call_groq_for_ex1_example():
    payload = {
        "model": "openai/gpt-oss-20b",
        "input": "Explique brièvement pourquoi 2197^(1/3) = 13 et montre le calcul."
    }
    try:
        resp = call_groq(payload)
        print("Groq response (summary):")
        print(resp)
    except Exception as e:
        print("Groq call failed:", e)

# Pour tester manuellement: décommente l'appel ci-dessous (après avoir exporté GROQ_API_KEY)
# if __name__ == "__main__":
#     call_groq_for_ex1_example()
PY

  rm "$tmp"
  echo "  patched header + example appended to $f"
done

echo "4) Done. Remember to export GROQ_API_KEY before running scripts:"
echo "   export GROQ_API_KEY=\"ta_cle_groq\""
echo "5) To test ex1_4 (réel call) run:"
echo "   python3 scripts/ex1_4.py && jq . outputs/ex1_4_output.json || python3 -m json.tool outputs/ex1_4_output.json"
echo "Note: if the Groq response structure differs, open outputs/ex1_4_output.json to inspect and adapt extraction logic."
