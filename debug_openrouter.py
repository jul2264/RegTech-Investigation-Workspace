import os
import requests
import json

API_KEY = os.getenv("OPENROUTER_API_KEY", "YOUR_OPENROUTER_KEY")
URL = "https://openrouter.ai/api/v1/chat/completions"

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
    "HTTP-Referer": "http://localhost:8501",
    "X-Title": "RegTech Debugger"
}

payload = {
    "model": "perplexity/sonar-pro",
    "messages": [
        {"role": "user", "content": "Test connection. Reply with 'OK'."}
    ],
    "max_tokens": 100
}

print(f"Testing OpenRouter API...")
print(f"URL: {URL}")
print(f"Model: {payload['model']}")
print("-" * 20)

try:
    response = requests.post(URL, headers=headers, json=payload)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")
except Exception as e:
    print(f"Error: {e}")
