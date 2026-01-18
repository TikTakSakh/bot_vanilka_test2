
import os
import requests
from config import config

def list_models():
    url = f"{config.OPENAI_BASE_URL}/models"
    headers = {
        "Authorization": f"Bearer {config.OPENAI_API_KEY}",
         "HTTP-Referer": "https://telegram-bot.local",
         "X-Title": "TG Bot"
    }
    
    print(f"Fetching models from {url}...")
    try:
        resp = requests.get(url, headers=headers)
        if resp.status_code == 200:
            models = resp.json().get('data', [])
            # print all gpt-4o models
            gpt_models = [m['id'] for m in models if 'gpt-4o' in m['id'].lower()]
            print("Found GPT-4o models:", json.dumps(gpt_models, indent=2))
        else:
            print(f"Error: {resp.status_code} - {resp.text}")
    except Exception as e:
        print(f"Request failed: {e}")

import json

if __name__ == "__main__":
    list_models()
