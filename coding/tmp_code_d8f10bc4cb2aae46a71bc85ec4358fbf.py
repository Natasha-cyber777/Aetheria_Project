

def predict_material_properties(compound_formula: str) -> dict:
    import random
    import os
    """
    Simulates computational prediction of material properties (bandgap, stability)
    for a given compound formula.
    """

    # Normalize the formula
    normalized_formula = compound_formula.replace(" ", "").upper()

    # Simulated values (mock predictions)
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
    Saves discovered material data to a persistent JSON Lines file.
    """

    # Add timestamp
    data["discovery_timestamp"] = datetime.now().isoformat()

    # Define log path locally
    discovery_log_file = os.path.join(os.getcwd(), "coding", "aetheria_discoveries.jsonl")

    # Ensure directory exists
    os.makedirs(os.path.dirname(discovery_log_file), exist_ok=True)

    try:
        with open(discovery_log_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(data) + '\n')
        print(f"Discovery data saved successfully to {discovery_log_file}: {data}")
    except Exception as e:
        print(f"Error saving discovery data: {e}")


