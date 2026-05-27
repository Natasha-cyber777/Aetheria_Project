"""
aetheria_tools.py

This module contains the tool functions for the Aetheria multi-agent system.
It is designed to be used with the Autogen library.
The tools here are specifically for querying and simulating materials science data,
leveraging both the real Materials Project API and enhanced mock data.
"""

# Standard library imports
import os
import json
import random
from datetime import datetime
from typing import Any, Dict, List, Optional
from dotenv import load_dotenv

# Third-party imports for API access and data handling
from pymatgen.ext.matproj import MPRester

# Load environment variables from .env file
load_dotenv()

# --- API Key Setup ---
# Get the Materials Project API key from the environment variables.
# You must have a .env file with MP_API_KEY="your_api_key_here"
MP_API_KEY = os.getenv("MP_API_KEY")

if not MP_API_KEY:
    print("Warning: MP_API_KEY not found in environment variables. Materials Project queries will not work.")
    MP_RESTER = None
else:
    try:
        # Initialize the MPRester with the API key
        MP_RESTER = MPRester(MP_API_KEY)
    except Exception as e:
        print(f"Error initializing MPRester: {e}")
        MP_RESTER = None

def get_compound_data_from_mp(element_pairs: List[str], bandgap_range: tuple) -> List[Dict[str, Any]]:
    """
    Queries the Materials Project database for compounds of a given element pair.
    
    Args:
        element_pairs (List[str]): A list of element pairs, e.g., ["Cd", "Te"].
        bandgap_range (tuple): A tuple of (min_bandgap, max_bandgap) in eV.
    
    Returns:
        List[Dict[str, Any]]: A list of dictionaries, each containing data for a compound.
    """
    if not MP_RESTER:
        print("MP_RESTER not initialized. Cannot perform database query.")
        return []
    
    results = []
    # The 'search' method should be called directly on the MPRester instance.
    try:
        docs = MP_RESTER.search(
            chemsys=element_pairs, 
            band_gap={"$gte": bandgap_range[0], "$lte": bandgap_range[1]},
            fields=["task_id", "chemical_formula", "band_gap", "e_above_hull"]
        )
    except Exception as e:
        print(f"An error occurred during the database search: {e}")
        return []

    for doc in docs:
        results.append({
            "chemical_formula": doc.get("chemical_formula"),
            "bandgap_eV": doc.get("band_gap"),
            "e_above_hull": doc.get("e_above_hull"),
            "source": f"Materials Project (mp-{doc.get('task_id')})"
        })
        
    return results

# --- Tool Functions for Aetheria Agents ---

def query_materials_database(query_params: dict) -> list:
    """
    Queries materials databases (currently Materials Project) for compounds matching criteria.
    This function acts as the public interface for the Hypothesis_Agent.

    Args:
        query_params (dict): A dictionary of parameters for the query (e.g., {'elements': ['Ga', 'P'],
        'bandgap_range': [1.0, 2.0], 'stability_range': [-0.1, 0.0]}).
    
    Returns:
        List[Dict[str, Any]]: A list of dictionaries, each describing a candidate compound.
    """
    print(f"\nTOOL_CALL: Querying materials database with params: {query_params}")
    
    element_pairs = query_params.get('elements', None)
    bandgap_range = query_params.get('bandgap_range', (1.0, 2.0))
    stability_range = query_params.get('stability_range', None)

    if not element_pairs:
        # If no elements are specified, perform a mock search on common semiconductors
        elements_to_try = [
            ["Cd", "Te"], ["Cd", "Se"], ["Zn", "S"], ["In", "P"], ["Ga", "As"]
        ]
        
        results = []
        for pair in elements_to_try:
            results.extend(get_compound_data_from_mp(pair, bandgap_range))
    else:
        results = get_compound_data_from_mp(element_pairs, bandgap_range)
        
    if not results:
        print("No compounds found matching the criteria. Returning an empty list.")
        return []
    
    # Filter for thermodynamic stability if a range is provided
    if stability_range:
        min_stab, max_stab = stability_range
        stable_results = [r for r in results if r.get("e_above_hull", 100) >= min_stab and r.get("e_above_hull", 100) <= max_stab]
    else:
        # Default stability filter from the old version
        stable_results = [r for r in results if r.get("e_above_hull", 100) < 0.05]
    
    # Remove duplicates
    unique_results = []
    seen_formulas = set()
    for res in stable_results:
        formula = res.get("chemical_formula")
        if formula and formula not in seen_formulas:
            unique_results.append(res)
            seen_formulas.add(formula)

    print(f"TOOL_OUTPUT: Found {len(unique_results)} stable, unique compounds.")
    return unique_results

def predict_material_properties(compound_formula: str) -> dict:
    """
    Simulates computational prediction of material properties (bandgap, stability)
    for a given compound formula (e.g., DFT calculation).
    """
    print(f"\nTOOL_CALL: Simulating property prediction for {compound_formula}")

    normalized_formula = compound_formula.replace(" ", "").upper()
    
    # Enhanced mock data from the previous version of the tool
    if "TLHGCL3" in normalized_formula:
        bandgap_eV = round(random.uniform(1.48, 1.52), 2)
        stability_eV_atom = round(random.uniform(-0.2, -0.05), 2)
    elif "CUSN" in normalized_formula:
        bandgap_eV = round(random.uniform(1.4, 1.6), 2)
        stability_eV_atom = round(random.uniform(-0.1, 0.0), 2)
    elif "FESI2" in normalized_formula:
        bandgap_eV = round(random.uniform(0.8, 0.9), 2)
        stability_eV_atom = round(random.uniform(-0.1, -0.01), 2)
    elif "ZNSN" in normalized_formula:
        bandgap_eV = round(random.uniform(1.8, 2.2), 2)
        stability_eV_atom = round(random.uniform(-0.05, 0.05), 2)
    elif "SICO" in normalized_formula:
        bandgap_eV = round(random.uniform(1.3, 1.7), 2)
        stability_eV_atom = round(random.uniform(-0.25, 0.0), 2)
    else:
        bandgap_eV = round(random.uniform(0.5, 3.5), 2)
        stability_eV_atom = round(random.uniform(-0.5, 0.5), 2)

    result = {
        "compound_formula": compound_formula,
        "bandgap_eV": bandgap_eV,
        "stability_eV_atom": stability_eV_atom
    }
    print(f"TOOL_OUTPUT: Properties for {compound_formula}: {result}")
    return result

def simulate_characterization_experiments(compound_formula: str) -> dict:
    """
    Simulates various experimental characterization techniques for a given compound.
    This is a mock function, enhanced with specific compound data.
    """
    print(f"\nTOOL_CALL: Simulating characterization experiments for {compound_formula}")
    normalized_formula = compound_formula.replace(" ", "").upper()

    confirmation = False
    details = {}

    if "TLHGCL3" in normalized_formula:
        confirmation = True
        details = {
            "XRD": "Crystal structure consistent with TlHgCl3 (Perovskite-like)",
            "IR": "Peaks at 357 cm^-1 and 472 cm^-1 (metal-halogen bonds)",
            "Raman": "Peaks at 123 cm^-1, 142 cm^-1, and 173 cm^-1",
            "XPS": "Core-level binding energies consistent with Tl, Hg, Cl; minimal impurities"
        }
    elif "CUSN" in normalized_formula or "SICO" in normalized_formula:
        confirmation = True
        details = {
            "XRD": "Observed crystal structure matches predicted for " + normalized_formula,
            "Spectroscopy": "Spectra show features typical for this binary compound class."
        }
    else:
        confirmation = random.choice([True, False])
        if confirmation:
            details = {"Note": "Simulated characterization provides general confirmation."}
        else:
            details = {"Note": "Simulated characterization indicates unexpected phases or impurities."}

    result = {
        "compound_formula": compound_formula,
        "identity_confirmed": confirmation,
        "characterization_details": details
    }
    print(f"TOOL_OUTPUT: Characterization results for {compound_formula}: {result}")
    return result

def simulate_application_design(compound_formula: str, application_type: str, design_params: dict) -> dict:
    """
    Simulates the design and performance prediction for a specific application.
    This is a mock function, enhanced with specific compound performance data.
    """
    print(f"\nTOOL_CALL: Simulating {application_type} design for {compound_formula} with params: {design_params}")

    normalized_formula = compound_formula.replace(" ", "").upper()
    
    performance = {}
    if application_type.lower() == "solar cell":
        efficiency = random.uniform(5.0, 15.0)  # Base efficiency
        power_output = random.uniform(0.1, 0.5)  # kW/m^2 (mock)
        voltage_current = "Typical IV curve expected"

        if normalized_formula in ["TLHGCL3", "CUSN", "SICO"]:  # Better performance for "good" materials
            efficiency = random.uniform(15.0, 25.0)
            power_output = random.uniform(0.5, 0.9)
            voltage_current = "Optimized IV curve expected with good fill factor"

        performance = {
            "efficiency_percent": round(efficiency, 2),
            "power_output_mock_kW_per_m2": round(power_output, 2),
            "voltage_current_characteristics": voltage_current
        }
    elif application_type.lower() == "optoelectronics":
        performance = {
            "response_time_ns": random.uniform(1, 100),
            "wavelength_range_nm": [random.uniform(400, 700), random.uniform(700, 1000)]
        }
    else:
        performance = {"Note": f"No specific simulation for {application_type} implemented yet."}

    result = {
        "compound_formula": compound_formula,
        "application_type": application_type,
        "simulated_performance": performance
    }
    print(f"TOOL_OUTPUT: Application design results for {compound_formula}: {result}")
    return result

def save_discovery_data(data: dict):
    """
    Saves discovered material data to a persistent storage (e.g., a JSON Lines file).
    """
    DISCOVERY_LOG_FILE = os.path.join(os.getcwd(), "aetheria_discoveries.jsonl")
    data["discovery_timestamp"] = datetime.now().isoformat()
    try:
        # Ensure the directory exists before writing
        os.makedirs(os.path.dirname(DISCOVERY_LOG_FILE), exist_ok=True)
        with open(DISCOVERY_LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(json.dumps(data) + '\n')
        print(f"\nTOOL_OUTPUT: Discovery data saved successfully to {DISCOVERY_LOG_FILE}: {data}")
    except Exception as e:
        print(f"\nTOOL_ERROR: Error saving discovery data: {e}")
