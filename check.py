import os
import httpx
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("ELEVENLABS_API_KEY")

def check_elevenlabs():
    if not API_KEY:
        print("[ERROR] ELEVENLABS_API_KEY not found in .env")
        return

    print(f"[INFO] Using API Key: {API_KEY[:4]}...{API_KEY[-4:]}")
    headers = {"xi-api-key": API_KEY}

    
    # Check user subscription and character usage
    try:
        response = httpx.get("https://api.elevenlabs.io/v1/user", headers=headers)
        if response.status_code == 200:
            data = response.json()
            subscription = data.get("subscription", {})
            chars_used = subscription.get("character_count", 0)
            chars_limit = subscription.get("character_limit", 0)
            print(f"[SUCCESS] API Key is valid!")
            print(f"[INFO] Usage: {chars_used} / {chars_limit} characters used")
            if chars_used >= chars_limit:
                print("[WARNING] QUOTA EXCEEDED! This is why you are getting the 402 error.")
        elif response.status_code == 401:
            print("[ERROR] Invalid API Key (401 Unauthorized)")
        elif response.status_code == 402:
            print("[ERROR] Payment Required (402). Your character limit has been reached.")
        else:
            print(f"[?] Unexpected Status Code: {response.status_code}")
            print(response.text)
    except Exception as e:
        print(f"[ERROR] Error connecting to ElevenLabs: {e}")


if __name__ == "__main__":
    check_elevenlabs()