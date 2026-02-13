import requests
import json

try:
    # Test chat with a question that should trigger A2UI
    res = requests.post("http://127.0.0.1:8001/chat", json={"question": "What is the ROI of using drones for a 50 acre farm?"})
    print("Status:", res.status_code)
    answer = res.json()["answer"]
    print("Raw Answer contains delimiter:", "---a2ui_JSON---" in answer)
    print("Full answer length:", len(answer))
    if "---a2ui_JSON---" in answer:
        json_part = answer.split("---a2ui_JSON---")[1].strip()
        print("Valid JSON:", json.loads(json_part)["type"])
except Exception as e:
    print("Error:", e)
