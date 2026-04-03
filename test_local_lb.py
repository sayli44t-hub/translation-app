import requests

url = "http://localhost:5000/translate"
payload = {"q":"Hello","source":"auto","target":"hi","format":"text"}

response = requests.post(url, json=payload)
print(response.status_code)
print(response.text)