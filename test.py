import requests

url = "http://127.0.0.1:5000/translate"  # Local LibreTranslate via Docker

payload = {
    "q": "Hello, how are you?",
    "source": "auto",
    "target": "es",
    "format": "text"
}

try:
    response = requests.post(url, json=payload, headers={"accept": "application/json"}, timeout=10)
    print("Status code:", response.status_code)
    print("Response text:", response.text)  # <-- inspect this first
    if response.status_code == 200:
        data = response.json()
        print("JSON:", data)
    else:
        print("Non-200 response")
except Exception as e:
    print("Error:", e)