import requests
import json

try:
    # Test interpolation
    res = requests.post("http://127.0.0.1:8001/roi", json={"farm_size_acres": 45})
    print("Status:", res.status_code)
    result = res.json()["result"]
    print("Raw Result contains delimiter:", "---a2ui_JSON---" in result)
    print("Full result length:", len(result))
    # print(result) # Might be too long for console sometimes
except Exception as e:
    print("Error:", e)
