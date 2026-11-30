import requests

url = "http://127.0.0.1:5000/legacy_pi"
payload_401 = {"username": "0123", "password": "wrong"}
response = requests.post(url, json=payload_401)
print(response.status_code)
print(response.json())

payload_200 = {"username": "0123", "password": "0123-pw"}
response = requests.post(url, json=payload_200)
print(response.status_code)
print(response.json())