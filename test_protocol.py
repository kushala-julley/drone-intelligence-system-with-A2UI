import requests
import json

URL = "http://127.0.0.1:8001/chat"
PAYLOAD = {"question": "What are the rules for nano drones in the green zone?"}

def test_a2ui_protocol():
    print("🚀 Testing A2UI Protocol Adherence...\n")
    try:
        response = requests.post(URL, json=PAYLOAD, timeout=10)
        data = response.json()
        answer = data.get("answer", "")

        if "---a2ui_JSON---" not in answer:
            print("❌ FAILED: No A2UI Delimiter found.")
            return

        print("✅ SUCCESS: A2UI Delimiter detected.")
        
        parts = answer.split("---a2ui_JSON---")
        raw_json = parts[1].strip()
        
        try:
            ui_data = json.loads(raw_json)
            if isinstance(ui_data, list):
                print("✅ SUCCESS: Following the 'List of Messages' official format.")
                if len(ui_data) > 0 and ui_data[0].get("op") == "render":
                    print("✅ SUCCESS: Official 'render' operation detected.")
            else:
                print("⚠️ WARNING: Sending single object instead of List. (A2UI Lite mode)")
            
            print("\n--- Detected UI Structure ---")
            print(json.dumps(ui_data, indent=2))
            
        except Exception as e:
            print(f"❌ FAILED: Invalid JSON structure: {e}")

    except Exception as e:
        print(f"❌ FAILED: Could not connect to API. Is your FastAPI server running? ({e})")

if __name__ == "__main__":
    test_a2ui_protocol()
