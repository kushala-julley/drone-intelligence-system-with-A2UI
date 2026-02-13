import streamlit as st
import requests
import json
import re

API_URL = "http://127.0.0.1:8001"

# ---------------- A2UI RENDERER ----------------
def render_a2ui(text: str):
    """Parses and renders official A2UI message lists."""
    if not text:
        return

    if "---a2ui_JSON---" not in text:
        st.write(text)
        return

    parts = text.split("---a2ui_JSON---")
    main_text = parts[0].strip()
    raw_json = parts[1].strip()

    if main_text:
        st.write(main_text)

    try:
        raw_data = json.loads(raw_json)
        
        # Robustness: Check if we have a single object or a formal A2UI message list
        if isinstance(raw_data, dict):
            messages = [{"op": "render", "item": raw_data}]
        else:
            messages = raw_data
        
        # Process each message
        for msg in messages:
            if msg.get("op") == "render":
                data = msg.get("item", {})
                
                if data.get("type") == "card":
                    with st.container(border=True):
                        if data.get("title"):
                            st.markdown(f"## {data['title']}")
                        
                        content = data.get("content", [])
                        
                        # Stats row
                        stats = [item for item in content if item.get("type") == "stat"]
                        if stats:
                            cols = st.columns(len(stats))
                            for i, stat in enumerate(stats):
                                cols[i].metric(stat["label"], stat["value"])
                        
                        # Other content
                        for item in content:
                            if item["type"] == "text":
                                st.write(item["value"])
                            elif item["type"] == "list":
                                for li in item.get("items", []):
                                    st.markdown(f"• {li}")
                            elif item["type"] == "info":
                                st.info(item["value"])
                            elif item["type"] == "warning":
                                st.warning(item["value"])
                            elif item["type"] == "expander":
                                with st.expander(item.get("label", "Details")):
                                    st.write(item["value"])
        
    except Exception as e:
        st.error(f"Render Error: {e}")
        st.code(raw_json)

st.set_page_config(
    page_title="Drone Intelligence System",
    layout="wide"
)

st.title("🚁 Drone Intelligence System")

tab1, tab2, tab3, tab4 = st.tabs([
    "Ask Drone AI",
    "ROI Calculator",
    "Flight Time Estimator",
    "DGCA Compliance Check"
])

# ---------------- CHAT (RAG) ----------------
with tab1:
    st.subheader("Ask drone-related questions")
    question = st.text_input("Enter your question")

    if st.button("Ask"):
        print(f"\n[FRONTEND] User Clicked 'Ask' - Question: {question}")
        try:
            res = requests.post(
                f"{API_URL}/chat",
                json={"question": question},
                timeout=90
            )

            if res.status_code != 200:
                st.error(f"API Error: {res.text}")
            else:
                data = res.json()
                print("[FRONTEND] Received response from AI Server. Rendering...")
                render_a2ui(data.get("answer", ""))

                if data.get("source"):
                    st.divider()
                    st.caption(f"📚 Sources: {data['source']}")

        except Exception as e:
            st.error(f"Error contacting API: {e}")


# ---------------- ROI CALCULATOR ----------------
with tab2:
    acres = st.number_input("Farm size (acres)", min_value=1, step=1)

    if st.button("Calculate ROI"):
        print(f"\n[FRONTEND] User Clicked 'Calculate ROI' - Size: {acres}")
        try:
            res = requests.post(
                f"{API_URL}/roi",
                json={"farm_size_acres": acres}
            )

            print("[FRONTEND] Received ROI card. Rendering...")
            render_a2ui(res.json()["result"])

        except Exception as e:
            st.error(f"Error: {e}")



# ---------------- FLIGHT TIME ESTIMATOR ----------------
with tab3:
    st.subheader("Drone Flight Time Estimator (Engineering Model)")

    battery_percent = st.slider("Battery Percentage (%)", 0, 100, 70)
    battery_capacity = st.number_input(
        "Battery Capacity (Ah)", min_value=1.0, value=10.0, step=0.5
    )
    motors = st.number_input(
        "Number of Motors", min_value=1, value=4, step=1
    )
    motor_current = st.number_input(
        "Motor Current per Motor (A)", min_value=1.0, value=8.0, step=0.5
    )

    if st.button("Estimate Flight Time"):
        print(f"\n[FRONTEND] User Clicked 'Estimate Flight Time' - Battery: {battery_percent}%")
        res = requests.post(
            f"{API_URL}/flight-time",
            json={
                "battery_percent": battery_percent,
                "battery_capacity_ah": battery_capacity,
                "motors": motors,
                "motor_current_a": motor_current
            }
        )

        print("[FRONTEND] Received Estimator card. Rendering...")
        render_a2ui(res.json()["result"])

# ---------------- DGCA COMPLIANCE CHECK ----------------
with tab4:
    st.subheader("DGCA Drone Compliance Checker")

    weight = st.number_input("Drone Weight (kg)", min_value=0.1, step=0.1)
    zone = st.selectbox("Airspace Zone", ["green", "yellow", "red"])

    if st.button("Check Compliance"):
        print(f"\n[FRONTEND] User Clicked 'Check Compliance' - Weight: {weight}kg")
        try:
            res = requests.post(
                f"{API_URL}/compliance",
                json={
                    "drone_weight_kg": weight,
                    "zone": zone
                },
                timeout=10
            )

            if res.status_code != 200:
                st.error(f"API Error: {res.text}")
            else:
                data = res.json()
                print("[FRONTEND] Received Compliance card. Rendering...")
                render_a2ui(data["result"])

        except Exception as e:
            st.error(f"Error: {e}")
