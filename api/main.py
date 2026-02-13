from fastapi import FastAPI
from api.schemas import ChatRequest, ROIRequest, FlightRequest, ComplianceRequest

from rag.retriever import retrieve_answer
from mcp_server.roi_calculator import calculate_roi
from mcp_server.flight_time_estimator import estimate_flight_time
from mcp_server.compliance_checker import check_compliance
import logging
import time

# Configure logging to print to console
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - [DRONE-SYSTEM] - %(message)s'
)
logger = logging.getLogger("DroneAPI")

app = FastAPI(title="Drone Intelligence System API")

@app.get("/")
def root():
    return {"status": "Drone Intelligence API running"}

# ---------------- RAG CHAT ----------------
@app.post("/chat")
def chat(req: ChatRequest):
    print(f"\n[STEP 1] Received AI Chat Request: '{req.question}'")
    logger.info(f"Processing chat query...")
    
    start_time = time.time()
    result = retrieve_answer(req.question)
    duration = time.time() - start_time
    
    print(f"[STEP 4] AI Chat Response generated in {duration:.2f}s")
    logger.info("Chat request completed successfully.")

    if isinstance(result, str):
        return {"answer": result, "source": "RAG Knowledge Base"}
    return result

# ---------------- MCP TOOLS ----------------
@app.post("/roi")
def roi(req: ROIRequest):
    print(f"\n[STEP 1] Received ROI Tool Trigger: {req.farm_size_acres} acres")
    logger.info("Executing ROI Calculation engine...")
    
    res = calculate_roi(req.farm_size_acres)
    
    print("[STEP 3] ROI Calculation complete. Returning A2UI Card.")
    return {"result": res}

@app.post("/flight-time")
def flight_time(req: FlightRequest):
    print(f"\n[STEP 1] Received Flight Time Estimator Trigger: {req.battery_percent}% Battery")
    logger.info("Executing Engineering Physics model...")
    
    res = estimate_flight_time(
        req.battery_percent,
        req.battery_capacity_ah,
        req.motors,
        req.motor_current_a
    )
    
    print("[STEP 3] Flight Time Estimation complete. Returning A2UI Card.")
    return {"result": res}

@app.post("/compliance")
def compliance(req: ComplianceRequest):
    print(f"\n[STEP 1] Received DGCA Compliance Trigger: {req.drone_weight_kg}kg in {req.zone}")
    logger.info("Checking DGCA Rulebook...")
    
    res = check_compliance(req.drone_weight_kg, req.zone)
    
    print("[STEP 3] Compliance Check complete. Returning A2UI Card.")
    return {"result": res}

