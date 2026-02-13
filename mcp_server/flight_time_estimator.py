import logging
logger = logging.getLogger("FlightTime_Tool")

def estimate_flight_time(
    battery_percent: int,
    battery_capacity_ah: float,
    motors: int,
    motor_current_a: float
):
    """
    Estimate drone flight time using engineering formula.
    """

    logger.info("Step 1: Starting engineering flight-time physics model")
    EFFICIENCY = 0.8

    # Total flight time at 100%
    total_flight_time = (
        battery_capacity_ah
        / (motors * motor_current_a)
        * 60
        * EFFICIENCY
    )

    remaining_time = total_flight_time * (battery_percent / 100)

    logger.info(f"Step 2: Estimation complete - {remaining_time:.1f} mins found")
    # ---- Final Output ----
    text_answer = (
        f"With a battery level of {battery_percent}%, battery capacity of "
        f"{battery_capacity_ah}Ah, and {motors} motors drawing approximately "
        f"{motor_current_a}A each, the drone is expected to fly for "
        f"approximately {remaining_time:.1f} minutes. Actual flight time may "
        f"vary based on payload, wind conditions, and maneuvering."
    )

    a2ui_json = {
        "type": "card",
        "title": "Flight Duration Estimate",
        "content": [
            {"type": "stat", "label": "Remaining Time", "value": f"{remaining_time:.1f} min"},
            {"type": "stat", "label": "Full Capacity", "value": f"{total_flight_time:.1f} min"},
            {"type": "text", "value": text_answer},
            {"type": "info", "value": "Estimate assumes 80% efficiency factor."}
        ]
    }

    import json
    return f"{text_answer}\n\n---a2ui_JSON---\n[{{\"op\": \"render\", \"item\": {json.dumps(a2ui_json)}}}]"
