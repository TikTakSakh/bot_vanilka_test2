
import requests

FILE_ID = "1eZ7M_wkqiBW8fb2yCFfT3eg9yxWIud8b"
URL = f"https://docs.google.com/document/d/{FILE_ID}/export?format=txt"

try:
    print(f"Checking {URL}...")
    response = requests.get(URL, allow_redirects=True)
    print(f"Status Code: {response.status_code}")
    if response.status_code == 200:
        # Check if it redirected to a login page (common with Google Docs)
        if "google.com/accounts" in response.url or "AccountChooser" in response.url:
             print("[FAIL] Redirected to Login Page. File is private.")
        else:
             print("[SUCCESS] File is downloadable. Content length:", len(response.text))
             print("Preview:", response.text[:100])
    else:
        print(f"[FAIL] HTTP {response.status_code}")
except Exception as e:
    print(f"[ERROR] {e}")
