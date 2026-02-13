import pickle
from rag.vectorstore import VectorStore
import numpy as np
import requests
import json

# Ollama Configuration
OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3.2"  # or "llama3.1"

 # Load vectorizer
with open("tfidf.pkl", "rb") as f:
    vectorizer = pickle.load(f)

store = VectorStore()
store.load()

def call_ollama(query: str, context: str):
    """Generates a response using local Ollama LLM with A2UI support."""
    prompt = f"""
    You are an expert Drone Intelligence System. 
    Use the following pieces of retrieved context to answer the user's question. 
    
    --- A2UI AGENT INTEGRATION PROTOCOL ---
    Your goal is to help users with drone data using a rich UI.
    
    1. First part: Helpful, conversational text response.
    2. Second part: The A2UI JSON MUST be placed at the very end, enclosed within '---a2ui_JSON---' delimiters.
    3. The JSON part MUST be a LIST of A2UI messages (arrays).
    4. Each message should use an operation like "render".

    --- UI TEMPLATE RULES ---
    - Use "render" operation to display cards.
    - Component types: "card", "stat", "text", "list", "expander".
    - A card should have a "title" and "content" (list of items).

    Format Example:
    Your conversational text answer here.

    ---a2ui_JSON---
    [
      {{
        "op": "render",
        "item": {{
          "type": "card",
          "title": "Drone Specifications",
          "content": [
            {{"type": "stat", "label": "Max Weight", "value": "2.5 kg"}},
            {{"type": "list", "items": ["Feature A", "Feature B"]}},
            {{"type": "expander", "label": "Technical details", "value": "Detailed specs here"}}
          ]
        }}
      }}
    ]

    Context:
    {context}

    Question: {query}

    Answer:
    """
    
    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.1 # Low temperature for better formatting consistency
        }
    }

    try:
        response = requests.post(OLLAMA_URL, json=payload, timeout=90)
        response.raise_for_status()
        raw_response = response.json().get("response", "Error: No response from model.")
        return raw_response
    except Exception as e:
        return f"Error connecting to Ollama: {str(e)}"

def retrieve_answer(query: str):
    q = query.lower()
    query_vec = vectorizer.transform([query]).toarray()[0]

    # 🔹 Decide intent
    print(f"[STEP 2] Retrieval Engine: Searching Vector Database...")
    if any(k in q for k in ["rule", "dgca", "regulation", "compliance"]):
        top_k = 5
        allowed_sources = [
            "dgca_rules.txt",
            "Airspace_zones.txt",
            "drone_registration.txt",
            "pilot_licensing.txt",
            "penalties_compliance.txt"
        ]

    elif any(k in q for k in ["price", "cost", "range"]):
        top_k = 2
        allowed_sources = ["agriculture_drone_market_2025.txt"]

    elif "airspace" in q or "zone" in q:
        top_k = 2
        allowed_sources = ["Airspace_zones.txt"]

    else:
        top_k = 3
        allowed_sources = None  # fallback

    results = store.search(query_vec, top_k=top_k)

    # 🔹 Filter by source if needed
    if allowed_sources:
        results = [r for r in results if r["source"] in allowed_sources]

    if not results:
        print("[STEP 2] ⚠️ No relevant context found.")
        return {
            "answer": "No relevant information found in the knowledge base.",
            "source": None
        }

    # 🔹 Combine context
    context = "\n\n".join(r["text"] for r in results)
    sources = ", ".join(sorted(set(r["source"] for r in results)))
    
    print(f"[STEP 2] Found {len(results)} context chunks from: {sources}")
    print(f"[STEP 3] Sending context to Ollama (Llama 3.2)...")

    # 🔹 Generate Final Answer using Ollama
    final_answer = call_ollama(query, context)

    return {
        "answer": final_answer.strip(),
        "source": sources
    }


# ---------------- CLI MODE (OPTIONAL TESTING) ----------------

if __name__ == "__main__":
    while True:
        query = input("\nAsk a question (or type 'exit'): ")
        if query.lower() == "exit":
            break

        result = retrieve_answer(query)
        print("\nSource:", result["source"])
        print("\nAnswer:", result["answer"])
