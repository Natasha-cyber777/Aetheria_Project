class CriticAgent:
    """
    A specialized agent for evaluating a material's predicted properties.
    It determines if a proposed compound meets the mission's criteria.
    """

    def __init__(self):
        """Initializes the CriticAgent with the mission's objective."""
        self.target_bandgap = 1.5  # in eV
        self.bandgap_tolerance = 0.2 # in eV, allows for a range of 1.3 to 1.7 eV
        self.max_e_above_hull = 0.05 # in eV/atom, a threshold for stability
        print("CriticAgent initialized with mission criteria.")

    def evaluate_proposal(self, predicted_properties):
        """
        Evaluates a compound's predicted properties to determine if the mission is a success.

        Args:
            predicted_properties (dict): A dictionary of properties predicted by the
                                        PropertyPredictorAgent.

        Returns:
            dict: A dictionary containing the evaluation result and a status message.
        """
        print("CriticAgent is evaluating the proposal...")

        # Initialize the result dictionary
        result = {
            "status": "failure",
            "reason": "The compound did not meet one or more criteria.",
            "met_criteria": {
                "bandgap_target": False,
                "stability_target": False
            }
        }
        
        # Check if the predicted_properties dictionary is valid
        if not predicted_properties or "bandgap_eV" not in predicted_properties or "e_above_hull_eV_atom" not in predicted_properties:
            result["reason"] = "Invalid or incomplete predicted properties provided."
            print(f"Evaluation failed: {result['reason']}")
            return result
        
        # Evaluate the bandgap
        bandgap = predicted_properties["bandgap_eV"]
        if isinstance(bandgap, (int, float)):
            if abs(bandgap - self.target_bandgap) <= self.bandgap_tolerance:
                result["met_criteria"]["bandgap_target"] = True
                print("✓ Bandgap target met.")
            else:
                print(f"✗ Bandgap {bandgap} eV is outside the target range.")
        else:
            print("✗ Bandgap is not a numeric value.")
        
        # Evaluate the stability
        e_above_hull = predicted_properties["e_above_hull_eV_atom"]
        if isinstance(e_above_hull, (int, float)):
            if e_above_hull <= self.max_e_above_hull:
                result["met_criteria"]["stability_target"] = True
                print("✓ Stability target met.")
            else:
                print(f"✗ Compound is too unstable (e_above_hull = {e_above_hull} eV/atom).")
        else:
            print("✗ Stability is not a numeric value.")
        
        # Determine the final status
        if result["met_criteria"]["bandgap_target"] and result["met_criteria"]["stability_target"]:
            result["status"] = "success"
            result["reason"] = "The compound meets all mission criteria. Mission success!"
            print("Evaluation successful. Mission complete.")
        else:
            print("Evaluation failed. Criteria not met. Mission must iterate.")
            
        return result

# Example usage (for testing purposes)
# if __name__ == "__main__":
#     critic = CriticAgent()
#     
#     # Test Case 1: Success
#     successful_proposal = {
#         "formula": "Hypothetical A",
#         "bandgap_eV": 1.45,
#         "e_above_hull_eV_atom": 0.01,
#         "stability_status": "stable"
#     }
#     result_success = critic.evaluate_proposal(successful_proposal)
#     print(result_success)
#     
#     # Test Case 2: Failure (bandgap too high)
#     failed_proposal_bandgap = {
#         "formula": "Hypothetical B",
#         "bandgap_eV": 2.1,
#         "e_above_hull_eV_atom": 0.0,
#         "stability_status": "stable"
#     }
#     result_fail_bandgap = critic.evaluate_proposal(failed_proposal_bandgap)
#     print(result_fail_bandgap)
#     
#     # Test Case 3: Failure (unstable)
#     failed_proposal_stability = {
#         "formula": "Hypothetical C",
#         "bandgap_eV": 1.5,
#         "e_above_hull_eV_atom": 0.5,
#         "stability_status": "unstable"
#     }
#     result_fail_stability = critic.evaluate_proposal(failed_proposal_stability)
#     print(result_fail_stability)
