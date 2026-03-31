import sys
import os
import requests

try:
    from dotenv import load_dotenv
    load_dotenv(dotenv_path="funsi-main/.gitignore/.env")
    API_TOKEN = os.getenv('ARIADNE_API_TOKEN', 'sk-proj-YOUR-TOKEN')
    print("✅ API token loaded" if API_TOKEN != 'sk-proj-YOUR-TOKEN' else "⚠️  Set ARIADNE_API_TOKEN in .env")
except ImportError:
    API_TOKEN = "sk-proj-YOUR-TOKEN"

BASE_URL = "https://ariadne.issel.ee.auth.gr/api"

def chat(message=None):
    response = requests.post(
        f"{BASE_URL}/v1/chat",
        headers={"Authorization": f"Bearer {API_TOKEN}"},
        json={
            "provider": "gcp",
            "model": "claude-sonnet-4",
            "message": message,
            "max_tokens": 500
        }
    )
    data = response.json()
    if 'content' in data and data['content']:
        return data['content'][0]['text']
    else:
        error_msg = data.get('error') or data.get('message') or "No content"
        return f"❌ API call failed: {error_msg}"



def call(message):
    if API_TOKEN == "sk-proj-YOUR-TOKEN" or not API_TOKEN:
        print("\n⚠️  Set ARIADNE_API_TOKEN in .env file")
        sys.exit(1)
    try:
        result = chat(message)
        return result
    except KeyboardInterrupt:
        print("Interrupted")
        sys.exit(0)




def main():
    test_message = input()
    call(test_message)
