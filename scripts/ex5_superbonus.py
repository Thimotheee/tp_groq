#!/usr/bin/env python3
import os, json, requests

# Définition du chemin de sortie pour le fichier JSON
OUT_JSON = os.path.join(os.path.dirname(__file__), "..", "outputs", "ex5_superbonus_output.json")
os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)

# Fonction pour récupérer la clé API GROQ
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

# Fonction pour appeler l'API Groq avec l'intégration MCP
def call_groq_mcp_fetch():
    key = get_api_key()
    if not key:
        # Si la clé est absente, on retourne une info pour éviter une erreur
        return {"groq_available": False}
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json"
    }
    # Payload pour demander la lecture de la page d'accueil de meteofrance.mq/fr via MCP Fetch
    payload = {
        "model": "openai/gpt-oss-120b",  # Modèle compatible MCP
        "messages": [
            {"role": "user", "content": "Lis et résume la page d'accueil de https://meteofrance.mq/fr en 5 points."}
        ],
        "tools": [
            {
                "type": "mcp",  # Outil MCP Fetch pour récupérer le contenu web
                "server_url": "https://mcp.so/server/"  # Serveur MCP Fetch (exemple)
            }
        ],
        "tool_choice": "required",  # On oblige l'utilisation de l'outil MCP
        "stream": False
    }
    # Appel HTTP POST à l'API Groq
    resp = requests.post(url, headers=headers, json=payload, timeout=60)
    try:
        resp.raise_for_status()  # Vérifie que la requête s'est bien passée
        return resp.json()       # Retourne la réponse JSON de Groq
    except Exception as e:
        # En cas d'erreur, on retourne les infos pour le debug
        return {"groq_error": str(e), "status": resp.status_code, "body": resp.text}

# Fonction principale
def main():
    result = call_groq_mcp_fetch()  # Appel de la fonction d'intégration MCP
    # Sauvegarde du résultat dans le fichier de sortie
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print("Écrit:", OUT_JSON)

# Point d'entrée du script
if __name__ == "__main__":
    main()