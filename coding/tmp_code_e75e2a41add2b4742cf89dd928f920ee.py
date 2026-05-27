

def predict_material_properties(compound_formula: str) -> dict:
    import random
    import os
    """
    Simulates computational prediction of material properties (bandgap, stability)
    for a given compound formula.

    This is a mock function. In a real-world scenario, this would interface with
    actual computational chemistry software (e.g., DFT calculations).

    Args:
        compound_formula (str): The chemical formula of the compound (e.g., "ZnO", "TlHgCl3").

    Returns:
        dict: A dictionary containing the compound formula, simulated bandgap,
              and simulated stability (formation energy).
    """
    # Normalize the formula for consistent mock prediction
    normalized_formula = compound_formula.replace(" ", "").upper()

    # Define some mock properties based on predefined logic
    # In a real system, this would be a complex simulation or ML model
    bandgap_eV = None
    stability_eV_atom = None

    if "TLHGCL3" in normalized_formula:
        # Based on the previous conversation, we know TlHgCl3 is a target.
        # Let's make its properties consistent with the target.
        bandgap_eV = round(random.uniform(1.45, 1.55), 2) # Close to 1.5 eV
        stability_eV_atom = round(random.uniform(-0.2, 0.0), 2) # Stable
    elif "CDSE" in normalized_formula:
        bandgap_eV = round(random.uniform(1.65, 1.75), 2) # Known semiconductor
        stability_eV_atom = round(random.uniform(-0.1, 0.0), 2) # Stable
    elif "ZNTE" in normalized_formula:
        bandgap_eV = round(random.uniform(2.1, 2.3), 2)
        stability_eV_atom = round(random.uniform(-0.1, 0.0), 2)
    elif "PBTE" in normalized_formula:
        bandgap_eV = round(random.uniform(0.2, 0.4), 2) # Narrow bandgap semiconductor
        stability_eV_atom = round(random.uniform(-0.05, 0.0), 2)
    else:
        # For other compounds, generate random-ish but plausible values
        bandgap_eV = round(random.uniform(0.5, 3.5), 2)
        stability_eV_atom = round(random.uniform(-0.5, 0.5), 2) # Could be unstable

    # Ensure the 'coding' directory exists for the log file
    os.makedirs(os.path.dirname(DISCOVERY_LOG_FILE), exist_ok=True)

    result = {
        "compound_formula": compound_formula,
        "bandgap_eV": bandgap_eV,
        "stability_eV_atom": stability_eV_atom
    }
    print(f"Simulated properties for {compound_formula}: {result}")
    return result


def save_discovery_data(data: dict):
    import os  # ✅ Add here too, just to be safe
    import json
    from datetime import datetime
    """
    Saves discovered material data to a persistent storage (e.g., a JSON Lines file).

    Args:
        data (dict): A dictionary containing the material discovery details.
                     Expected keys: 'compound_formula', 'bandgap_eV', 'stability_eV_atom'.
    """
    # Add a timestamp to the saved data
    data["discovery_timestamp"] = datetime.now().isoformat()

    try:
        with open(DISCOVERY_LOG_FILE, 'a') as f:
            # Explicitly specifying encoding is good practice, though not strictly required for this issue.
            f.write(json.dumps(data) + '\n')
        print(f"Discovery data saved successfully to {DISCOVERY_LOG_FILE}: {data}")
    except Exception as e:
        print(f"Error saving discovery data: {e}")
        # In a real application, more robust error handling or logging would be here.


