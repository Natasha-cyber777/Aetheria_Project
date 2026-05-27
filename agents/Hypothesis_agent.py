import requests
import json
import time

# For the purpose of this example, we'll use a placeholder API key.
# In a real-world application, this should be handled securely.
GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"
API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-05-20:generateContent"

class HypothesisAgent:
    """
    A specialized agent for generating novel material hypotheses.
    It takes a research summary and a target objective to propose new compounds.
    """

    def __init__(self, api_key=GEMINI_API_KEY):
        """Initializes the HypothesisAgent with the necessary API key."""
        self.api_key = api_key
        print("HypothesisAgent initialized.")

    def _call_gemini_api(self, user_query, system_prompt=""):
        """
        Internal method to make a request to the Gemini API for creative generation.
        """
        payload = {
            "contents": [{"parts": [{"text": user_query}]}],
            "systemInstruction": {"parts": [{"text": system_prompt}]},
            "generationConfig": {
                "responseMimeType": "application/json",
                "responseSchema": {
                    "type": "OBJECT",
                    "properties": {
                        "compound_name": {"type": "STRING"},
                        "formula": {"type": "STRING"},
                        "reasoning": {"type": "STRING"},
                        "similar_compounds": {
                            "type": "ARRAY",
                            "items": {"type": "STRING"}
                        }
                    },
                    "required": ["compound_name", "formula", "reasoning"]
                }
            }
        }

        headers = {
            "Content-Type": "application/json"
        }

        try:
            response = requests.post(
                f"{API_URL}?key={self.api_key}",
                headers=headers,
                data=json.dumps(payload)
            )
            response.raise_for_status()  # Raise HTTPError for bad responses (4xx or 5xx)
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error calling Gemini API: {e}")
            return None

    def propose_compound(self, research_summary):
        """
        Proposes a new compound based on a summary of research findings.
        
        Args:
            research_summary (str): A string summarizing the research findings.
        
        Returns:
            dict: A structured proposal for a new compound, or None on failure.
        """
        print("HypothesisAgent is proposing a new compound...")
        user_query = (
            f"Based on the following research summary, propose a novel stable binary "
            f"inorganic compound with a bandgap around 1.5 eV. "
            f"Provide a name, chemical formula, and detailed reasoning for your choice. "
            f"Also, list a few known compounds with similar properties for comparison.\n\n"
            f"Research Summary: {research_summary}"
        )
        system_prompt = (
            "You are a brilliant materials scientist. "
            "Your task is to creatively propose a new, plausible material that fits "
            "a specific set of criteria. The output must be a valid JSON object."
        )

        for attempt in range(3):  # Retry up to 3 times
            response_json = self._call_gemini_api(user_query, system_prompt)
            if response_json and 'candidates' in response_json:
                try:
                    text_content = response_json['candidates'][0]['content']['parts'][0]['text']
                    # The response is a string that needs to be parsed as JSON
                    parsed_proposal = json.loads(text_content)
                    print("Hypothesis proposed successfully.")
                    return parsed_proposal
                except (json.JSONDecodeError, KeyError) as e:
                    print(f"Failed to parse JSON response on attempt {attempt + 1}: {e}")
                    time.sleep(2 ** attempt)  # Exponential backoff
            else:
                print(f"Hypothesis generation failed on attempt {attempt + 1}. Retrying...")
                time.sleep(2 ** attempt)  # Exponential backoff
        
        print("Failed to generate a valid hypothesis after multiple attempts.")
        return None

# Example usage (for testing purposes)
# if __name__ == "__main__":
#     # This part can be uncommented and run to test the agent independently.
#     research_data = """
#     Known compounds with ~1.5 eV bandgaps include Cadmium Telluride (CdTe) and Copper Indium Gallium Selenide (CIGS).
#     These materials are effective for solar cells but can be toxic (Cd) or expensive (In, Ga).
#     Alternatives are being sought in oxide and nitride systems.
#     """
#     agent = HypothesisAgent()
#     proposal = agent.propose_compound(research_data)
#     if proposal:
#         print("\n--- Proposed Compound ---")
#         print(json.dumps(proposal, indent=4))
