

def predict_material_properties_tool(compound_formula: str) -> dict:
    """
    Simulates computational prediction of material properties (bandgap, stability) for a given compound formula.
    Returns a dictionary with 'compound_formula', 'bandgap_eV', 'stability_eV_atom'.
    """
    return predict_material_properties(compound_formula)


def save_discovery_data_tool(data: dict):
    """
    Saves discovered material data to a persistent storage (e.g., a file).
    Expects a dictionary with keys like 'compound_formula', 'bandgap_eV', 'stability_eV_atom'.
    """
    return save_discovery_data(data)


