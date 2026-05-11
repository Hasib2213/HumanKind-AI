import os
import httpx
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("OPENAI_API_KEY")

def check_openai():
    if not API_KEY:
        print("[ERROR] OPENAI_API_KEY not found in .env")
        return

    print(f"[INFO] Using API Key: {API_KEY[:7]}...{API_KEY[-4:]}")
    headers = {"Authorization": f"Bearer {API_KEY}"}

    # Check OpenAI API by listing models
    try:
        response = httpx.get("https://api.openai.com/v1/models", headers=headers)
        if response.status_code == 200:
            print(f"[SUCCESS] API Key is valid!")
            print(f"[INFO] OpenAI models are accessible.")
        elif response.status_code == 401:
            print("[ERROR] Invalid API Key (401 Unauthorized)")
        else:
            print(f"[?] Unexpected Status Code: {response.status_code}")
            print(response.text)
    except Exception as e:
        print(f"[ERROR] Error connecting to OpenAI: {e}")


if __name__ == "__main__":
    check_openai()