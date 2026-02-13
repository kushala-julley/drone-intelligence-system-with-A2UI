import pandas as pd
import logging

logger = logging.getLogger("ROI_Tool")

ROI_FILE = "data/processed/use_case_roi.csv"

def calculate_roi(farm_size_acres: int):
    """
    Calculate ROI for agriculture drone usage.
    Uses linear interpolation if exact farm size is not available.
    Returns a human-readable explanation.
    """

    logger.info(f"Step 1: ROI calculation started for {farm_size_acres} acres")
    df = pd.read_csv(ROI_FILE).sort_values("farm_size_acres")
    sizes = df["farm_size_acres"].values

    # ---------------- BOUNDS CHECK ----------------
    if farm_size_acres < sizes.min() or farm_size_acres > sizes.max():
        logger.warning(f"Step 2: Request out of bounds ({farm_size_acres} acres)")
        text_answer = (
            f"ROI data is available only for farm sizes between "
            f"{int(sizes.min())} and {int(sizes.max())} acres."
        )
        # The original code already includes A2UI JSON for this exit point.
        # The provided 'Code Edit' snippet for this section was syntactically incorrect
        # and introduced undefined variables (render_a2ui, res).
        # Assuming the intent was to ensure A2UI is present, which it already is.
        return f"{text_answer}\n\n---a2ui_JSON---\n[{{\"op\": \"render\", \"item\": {{\"type\": \"card\", \"title\": \"Out of Range\", \"content\": [{{\"type\": \"warning\", \"value\": \"{text_answer}\"}}]}} }}]"

    # ---------------- EXACT MATCH ----------------
    if farm_size_acres in sizes:
        logger.info(f"Step 2: Exact match found for {farm_size_acres} acres")
        row = df[df["farm_size_acres"] == farm_size_acres].iloc[0]

        text_answer = (
            f"For a farm size of {farm_size_acres} acres, traditional spraying "
            f"would cost approximately ₹{int(row['traditional_cost_inr'])}. "
            f"Using agriculture drones reduces the cost to about "
            f"₹{int(row['drone_cost_inr'])}, resulting in estimated seasonal "
            f"savings of ₹{int(row['seasonal_savings_inr'])}."
        )
        a2ui_json = {
            "type": "card",
            "title": "ROI Analysis - Agriculture Drone (Exact Match)",
            "content": [
                {"type": "stat", "label": "Traditional Cost", "value": f"₹{int(row['traditional_cost_inr'])}"},
                {"type": "stat", "label": "Drone Cost", "value": f"₹{int(row['drone_cost_inr'])}"},
                {"type": "stat", "label": "Total Savings", "value": f"₹{int(row['seasonal_savings_inr'])}", "is_positive": True},
                {"type": "text", "value": text_answer}
            ]
        }
        import json
        return f"{text_answer}\n\n---a2ui_JSON---\n[{{\"op\": \"render\", \"item\": {json.dumps(a2ui_json)}}}]"

    # ---------------- INTERPOLATION ----------------
    logger.info(f"Step 2: Interpolating values for {farm_size_acres} acres")
    lower = df[df["farm_size_acres"] < farm_size_acres].iloc[-1]
    upper = df[df["farm_size_acres"] > farm_size_acres].iloc[0]

    ratio = (
        (farm_size_acres - lower["farm_size_acres"]) /
        (upper["farm_size_acres"] - lower["farm_size_acres"])
    )

    traditional_cost = round(
        lower["traditional_cost_inr"] +
        ratio * (upper["traditional_cost_inr"] - lower["traditional_cost_inr"])
    )

    drone_cost = round(
        lower["drone_cost_inr"] +
        ratio * (upper["drone_cost_inr"] - lower["drone_cost_inr"])
    )

    seasonal_savings = traditional_cost - drone_cost

    text_answer = (
        f"For a farm size of {farm_size_acres} acres, traditional spraying would "
        f"cost approximately ₹{traditional_cost}. Using agriculture drones "
        f"reduces the cost to about ₹{drone_cost}, resulting in estimated "
        f"seasonal savings of ₹{seasonal_savings}."
    )

    a2ui_json = {
        "type": "card",
        "title": "ROI Analysis - Agriculture Drone",
        "content": [
            {"type": "stat", "label": "Traditional Cost", "value": f"₹{traditional_cost}"},
            {"type": "stat", "label": "Drone Cost", "value": f"₹{drone_cost}"},
            {"type": "stat", "label": "Total Savings", "value": f"₹{seasonal_savings}", "is_positive": True},
            {"type": "text", "value": text_answer}
        ]
    }

    import json
    return f"{text_answer}\n\n---a2ui_JSON---\n[{{\"op\": \"render\", \"item\": {json.dumps(a2ui_json)}}}]"
