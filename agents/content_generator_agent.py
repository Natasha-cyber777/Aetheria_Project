import json

class ContentGeneratorAgent:
    """
    A specialized agent for generating human-readable reports based on mission data.
    It simulates an API call to an LLM to generate the report content.
    """

    def __init__(self):
        """Initializes the ContentGeneratorAgent."""
        print("ContentGeneratorAgent initialized.")

    def generate_report(self, mission_data):
        """
        Generates a summary report of a completed mission using an LLM.

        Args:
            mission_data (dict): A dictionary containing all relevant data for
                                 a single mission.

        Returns:
            str: A formatted string containing the generated report.
        """
        print("ContentGeneratorAgent is generating the final report...")

        initial_query = mission_data.get("initial_query", "N/A")
        proposed_compound = mission_data.get("proposed_compound", "N/A")
        predicted_properties = mission_data.get("predicted_properties", {})
        evaluation_result = mission_data.get("evaluation_result", {})

        prompt = f"""
        You are a senior materials science analyst. Write a concise, professional report summarizing the outcome of a material discovery mission.
        
        The mission's initial goal was: "{initial_query}"
        
        The proposed compound was: {proposed_compound}
        
        The predicted properties were:
        - Bandgap: {predicted_properties.get('bandgap_eV', 'N/A')} eV
        - Stability (Energy above hull): {predicted_properties.get('e_above_hull_eV_atom', 'N/A')} eV/atom
        
        The final evaluation status was: {evaluation_result.get('status', 'N/A')}
        
        Based on this information, please write a brief report detailing the mission's outcome.
        - Start with a clear headline summarizing the result (e.g., "Mission Success: Novel Compound Discovered" or "Mission Failed: Criteria Not Met").
        - Provide a short paragraph explaining whether the compound met the target bandgap and stability criteria.
        - Conclude with the final status of the mission (success or failure).
        """
        
        # --- LLM Call Simulation ---
        # This is where a real application would make an API call to an LLM
        # to generate the content based on the prompt.
        # For example, using the Gemini API:
        #
        # const payload = {{
        #     contents: [{{ parts: [{{ text: prompt }}] }}],
        #     tools: [{{ "google_search": {{}} }}],
        #     systemInstruction: {{
        #         parts: [{{ text: "Act as a world-class financial analyst. Provide a concise, single-paragraph summary of the key findings." }}]
        #     }},
        # }};
        #
        # fetch(API_URL, {{ ... }});
        
        # Simulated LLM response for demonstration
        if evaluation_result.get("status") == "success":
            simulated_response = f"""
Mission Success: Novel Compound Discovered

The Aetheria mission successfully identified a novel compound, {proposed_compound}, that meets the specified criteria for solar energy applications. The compound's predicted bandgap of {predicted_properties.get('bandgap_eV', 'N/A')} eV falls within the target range of approximately 1.5 eV, and its energy above hull of {predicted_properties.get('e_above_hull_eV_atom', 'N/A')} eV/atom indicates excellent stability. This discovery represents a significant step towards developing a new generation of high-efficiency materials.

Final Mission Status: Success.
"""
        else:
            simulated_response = f"""
Mission Failed: Criteria Not Met

The Aetheria mission did not result in a successful discovery during this iteration. The proposed compound, {proposed_compound}, was evaluated, but it failed to meet the mission's core criteria. Specifically, the predicted bandgap was {predicted_properties.get('bandgap_eV', 'N/A')} eV, which did not fall within the desired range, and the stability was {predicted_properties.get('e_above_hull_eV_atom', 'N/A')} eV/atom, which did not meet the stability threshold. The mission requires further iteration.

Final Mission Status: Failure.
"""

        print("Report generated.")
        return simulated_response.strip()

# Example usage (for testing purposes)
# if __name__ == "__main__":
#     content_generator = ContentGeneratorAgent()
#
#     # Sample data from a successful mission
#     successful_mission_data = {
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
#     report_success = content_generator.generate_report(successful_mission_data)
#     print("\n--- Generated Report (Success) ---")
#     print(report_success)
#     print("----------------------------------")
#
#     # Sample data from a failed mission
#     failed_mission_data = {
#         "mission_id": "mission_54321",
#         "initial_query": "Discover a stable binary inorganic compound with a bandgap around 1.5 eV.",
#         "proposed_compound": "Unstable ABC",
#         "predicted_properties": {
#             "formula": "Unstable ABC",
#             "bandgap_eV": 2.1,
#             "e_above_hull_eV_atom": 0.5
#         },
#         "evaluation_result": {
#             "status": "failure",
#             "reason": "The compound did not meet one or more criteria.",
#             "met_criteria": {
#                 "bandgap_target": False,
#                 "stability_target": False
#             }
#         }
#     }
#     report_failure = content_generator.generate_report(failed_mission_data)
#     print("\n--- Generated Report (Failure) ---")
#     print(report_failure)
#     print("----------------------------------")
