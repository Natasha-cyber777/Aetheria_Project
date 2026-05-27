import json
from datetime import datetime

class DataRecorderAgent:
    """
    A specialized agent for recording mission data, including hypotheses,
    predicted properties, and final evaluation results. In a real-world application,
    this agent would save data to a persistent database (e.g., Firestore).
    """

    def __init__(self):
        """Initializes the DataRecorderAgent."""
        print("DataRecorderAgent initialized.")

    def record_mission_data(self, mission_data):
        """
        Logs a completed mission's data.

        Args:
            mission_data (dict): A dictionary containing all relevant data for
                                 a single mission, from start to finish.
        """
        try:
            timestamp = datetime.now().isoformat()
            data_to_record = {
                "timestamp": timestamp,
                "mission_id": mission_data.get("mission_id", "N/A"),
                "initial_query": mission_data.get("initial_query", "N/A"),
                "proposed_compound": mission_data.get("proposed_compound", "N/A"),
                "predicted_properties": mission_data.get("predicted_properties", {}),
                "evaluation_result": mission_data.get("evaluation_result", {}),
                "final_status": mission_data.get("evaluation_result", {}).get("status", "N/A")
            }

            # In a real application, you would replace this print statement
            # with a call to a database API, e.g., a Firestore `add_document` function.
            print("\n--- DataRecorderAgent: Recording Mission Data ---")
            print(json.dumps(data_to_record, indent=2))
            print("-------------------------------------------------")
            print("Data recorded successfully (simulated).")

        except Exception as e:
            print(f"An error occurred while recording data: {e}")

# Example usage (for testing purposes)
# if __name__ == "__main__":
#     recorder_agent = DataRecorderAgent()
#
#     # Sample data from a successful mission
#     sample_data = {
#         "mission_id": "mission_12345",
#         "initial_query": "Discover a stable binary inorganic compound with a bandgap around 1.5 eV.",
#         "proposed_compound": "Hypothetical XYZ",
#         "predicted_properties": {
#             "formula": "Hypothetical XYZ",
#             "bandgap_eV": 1.55,
#             "e_above_hull_eV_atom": 0.02
#         },
#         "evaluation_result": {
#             "status": "success",
#             "reason": "The compound meets all mission criteria. Mission success!",
#             "met_criteria": {
#                 "bandgap_target": True,
#                 "stability_target": True
#             }
#         }
#     }
#
#     recorder_agent.record_mission_data(sample_data)
