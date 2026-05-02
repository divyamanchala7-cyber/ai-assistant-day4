import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()

PROVIDER = os.getenv("PROVIDER", "ollama")  # "api" or "ollama"

API_KEY = os.getenv("API_KEY")  
API_URL = os.getenv("API_URL", "https://api.openai.com/v1/chat/completions")

OLLAMA_URL = "http://localhost:11434/api/chat"
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3")


def stream_ai(messages, temperature=0.7):
    try:
        if PROVIDER == "api":
            headers = {
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json"
            }

            data = {
                "model": "gpt-4o-mini",
                "messages": messages,
                "temperature": temperature,
                "stream": True
            }

            with requests.post(API_URL, headers=headers, json=data, stream=True, timeout=60) as r:
                r.raise_for_status()

                for line in r.iter_lines():
                    if not line:
                        continue

                    decoded = line.decode("utf-8")

                    if decoded.startswith("data: "):
                        decoded = decoded[6:]

                    if decoded.strip() == "[DONE]":
                        break

                    try:
                        json_data = json.loads(decoded)
                        content = json_data["choices"][0]["delta"].get("content", "")
                        if content:
                            yield content
                    except:
                        continue

        else:
            # ------------------ OLLAMA STREAM ------------------
            data = {
                "model": OLLAMA_MODEL,
                "messages": messages,
                "stream": True,
                "options": {"temperature": temperature}
            }

            with requests.post(OLLAMA_URL, json=data, stream=True, timeout=180) as r:
                r.raise_for_status()

                for line in r.iter_lines():
                    if not line:
                        continue

                    try:
                        json_data = json.loads(line.decode("utf-8"))
                        content = json_data.get("message", {}).get("content", "")
                        if content:
                            yield content
                    except:
                        continue

    except requests.exceptions.Timeout:
        yield "\n⚠️ Request timed out."
    except requests.exceptions.HTTPError as e:
        yield f"\n⚠️ HTTP error: {e.response.status_code}"
    except Exception as e:
        yield f"\n⚠️ Error: {str(e)}"