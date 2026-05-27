from pymatgen.core import Composition
from pymatgen.analysis.pourbaix_diagram import PourbaixDiagram
from pymatgen.entries.computed_entries import ComputedEntry
from pymatgen.ext.matproj import MPRester
import numpy as np

# It is assumed that the pymatgen library is installed.
# If not, you can install it using:
# pip install pymatgen

class PropertyPredictorAgent:
    """
    A specialized agent for predicting a material's properties using computational methods.
    It leverages the pymatgen library to calculate key properties like stability and bandgap.
    """

    def __init__(self):
        """Initializes the PropertyPredictorAgent."""
        # This is a placeholder for the Materials Project API key.
        # In a real-world application, this should be handled securely.
        self.mpr = MPRester("YOUR_API_KEY")
        print("PropertyPredictorAgent initialized.")

    def predict_properties(self, compound_formula):
        """
        Predicts the properties of a given compound's chemical formula.

        Args:
            compound_formula (str): A string representing the chemical formula (e.g., "SrTiO3").

        Returns:
            dict: A dictionary of predicted properties, or None if the compound is not found.
        """
        try:
            print(f"Predicting properties for {compound_formula}...")
            # Use pymatgen to get data for the compound.
            entries = self.mpr.get_entries(compound_formula, inc_structure=True)

            if not entries:
                print(f"Compound {compound_formula} not found in the Materials Project database.")
                return None

            # For simplicity, we'll take the first entry. In a real scenario, you'd
            # need to choose the most stable structure.
            entry = entries[0]

            # Calculate stability relative to the hull.
            pourbaix_diagram = PourbaixDiagram(entries, comp_dict={})
            stability = pourbaix_diagram.get_decomp_and_e_above_hull(entry)
            e_above_hull = stability[1]
            stability_status = "stable" if np.isclose(e_above_hull, 0) else "unstable"

            # Get the bandgap.
            bandgap = entry.data.get("band_gap", "N/A")

            # Check for a more detailed bandgap value from the entry data if available
            if isinstance(bandgap, dict):
                bandgap = bandgap.get('value', 'N/A')

            predicted_properties = {
                "formula": compound_formula,
                "bandgap_eV": float(bandgap) if isinstance(bandgap, (int, float)) else bandgap,
                "e_above_hull_eV_atom": float(e_above_hull),
                "stability_status": stability_status,
                "notes": "Data retrieved from Materials Project (MPRester). Bandgap and stability values are based on computed data."
            }

            print(f"Prediction complete for {compound_formula}.")
            return predicted_properties

        except Exception as e:
            print(f"An error occurred during property prediction: {e}")
            return None

# Example usage (for testing purposes)
# if __name__ == "__main__":
#     agent = PropertyPredictorAgent()
#     # You can replace this with a hypothetical compound from the previous agent
#     compound_to_test = "Si"  # Silicon is a well-known semiconductor
#     properties = agent.predict_properties(compound_to_test)
#     if properties:
#         print("\n--- Predicted Properties ---")
#         print(f"Formula: {properties['formula']}")
#         print(f"Bandgap: {properties['bandgap_eV']} eV")
#         print(f"Stability: {properties['stability_status']}")
#         print(f"E above Hull: {properties['e_above_hull_eV_atom']} eV/atom")
# 
