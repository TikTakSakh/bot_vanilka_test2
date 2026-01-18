
import os
import requests
import json
from config import config

def test_embedding():
    url = f"{config.OPENAI_BASE_URL}/embeddings"
    headers = {
        "Authorization": f"Bearer {config.OPENAI_API_KEY}",
        "Content-Type": "application/json",
         "HTTP-Referer": "https://telegram-bot.local", # OpenRouter requirement
         "X-Title": "TG Bot" # OpenRouter requirement
    }
    data = {
        "model": "openai/text-embedding-3-small",
        "input": "Hello world"
    }
    
    print(f"Testing URL: {url}")
    print(f"Model: {data['model']}")
    
    try:
        resp = requests.post(url, headers=headers, json=data)
        print(f"Status Code: {resp.status_code}")
        print("Response Body:")
        print(resp.text)
    except Exception as e:
        print(f"Request failed: {e}")

if __name__ == "__main__":
    test_embedding()
