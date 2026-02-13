import requests
import json

try:
    res = requests.post("http://127.0.0.1:8001/roi", json={"farm_size_acres": 50})
    print("Status:", res.status_code)
    print("Output:", res.json()["result"])
except Exception as e:
    print("Error:", e)
