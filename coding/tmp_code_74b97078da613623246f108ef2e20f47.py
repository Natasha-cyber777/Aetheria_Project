

def predict_material_properties(compound_formula: str) -> dict:
    import random
    import os
    """
    Simulates computational prediction of material properties (bandgap, stability)
    for a given compound formula.
    """
    DISCOVERY_LOG_FILE = os.path.join(os.getcwd(), "coding", "aetheria_discoveries.jsonl")
    normalized_formula = compound_formula.replace(" ", "").upper()
    bandgap_eV = None
    stability_eV_atom = None

    if "TLHGCL3" in normalized_formula:
        bandgap_eV = round(random.uniform(1.45, 1.55), 2)
        stability_eV_atom = round(random.uniform(-0.2, 0.0), 2)
    elif "CDSE" in normalized_formula:
        bandgap_eV = round(random.uniform(1.65, 1.75), 2)
        stability_eV_atom = round(random.uniform(-0.1, 0.0), 2)
    elif "ZNTE" in normalized_formula:
        bandgap_eV = round(random.uniform(2.1, 2.3), 2)
        stability_eV_atom = round(random.uniform(-0.1, 0.0), 2)
    elif "PBTE" in normalized_formula:
        bandgap_eV = round(random.uniform(0.2, 0.4), 2)
        stability_eV_atom = round(random.uniform(-0.05, 0.0), 2)
    else:
        bandgap_eV = round(random.uniform(0.5, 3.5), 2)
        stability_eV_atom = round(random.uniform(-0.5, 0.5), 2)

    os.makedirs(os.path.dirname(DISCOVERY_LOG_FILE), exist_ok=True)
    result = {
        "compound_formula": compound_formula,
        "bandgap_eV": bandgap_eV,
        "stability_eV_atom": stability_eV_atom
    }
    print(f"Simulated properties for {compound_formula}: {result}")
    return result


def save_discovery_data(data: dict):
    import json
    import os
    from datetime import datetime
    """
    Saves discovered material data to a persistent storage (e.g., a JSON Lines file).
    """
    DISCOVERY_LOG_FILE = os.path.join(os.getcwd(), "coding", "aetheria_discoveries.jsonl")
    data["discovery_timestamp"] = datetime.now().isoformat()
    try:
        with open(DISCOVERY_LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(json.dumps(data) + '\n')
        print(f"Discovery data saved successfully to {DISCOVERY_LOG_FILE}: {data}")
    except Exception as e:
        print(f"Error saving discovery data: {e}")


