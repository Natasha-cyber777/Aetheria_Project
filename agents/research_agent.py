import requests
import json
import os
import time

# You will need to get your API key. For this example, we'll assume it's in a .env file.
# You will need to uncomment this section and configure your environment.
# from dotenv import load_dotenv
# load_dotenv()
# GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# For the purpose of this example, we'll use a placeholder API key.
# In a real-world application, this should be handled securely.
GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"
API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-05-20:generateContent"

class ResearchAgent:
    """
    A specialized agent for performing web-grounded research.
    It uses a search tool to find information and a content generation model to summarize it.
    """

    def __init__(self, api_key=GEMINI_API_KEY):
        """Initializes the ResearchAgent with the necessary API key."""
        self.api_key = api_key
        print("ResearchAgent initialized.")

    def _call_gemini_api(self, user_query, system_prompt="", use_search=True):
        """
        Internal method to make a request to the Gemini API.
        It can be configured to use Google Search for grounding.
        """
        payload = {
            "contents": [{"parts": [{"text": user_query}]}],
            "systemInstruction": {"parts": [{"text": system_prompt}]},
            "generationConfig": {
                "responseMimeType": "application/json",
                "responseSchema": {
                    "type": "ARRAY",
                    "items": {
                        "type": "OBJECT",
                        "properties": {
                            "title": {"type": "STRING"},
                            "content": {"type": "STRING"},
                            "source": {"type": "STRING"}
                        },
                        "required": ["title", "content", "source"]
                    }
                }
            }
        }

        if use_search:
            payload["tools"] = [{"google_search": {}}]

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

    def search_and_summarize(self, topic):
        """
        Performs a search on a given topic and returns a structured summary.
        
        Args:
            topic (str): The topic to research, e.g., "binary inorganic compounds with a 1.5 eV bandgap".
        
        Returns:
            list of dict: A list of structured summaries, or None on failure.
        """
        print(f"ResearchAgent is searching for: '{topic}'...")
        system_prompt = (
            "You are a world-class research assistant. "
            "Your task is to find and summarize key information about material properties. "
            "Return the data in a JSON array format, with each object containing a 'title', 'content', and 'source'. "
            "Focus on extracting specific data points like bandgap, stability, and synthesis methods."
        )

        for attempt in range(3):  # Retry up to 3 times
            response_json = self._call_gemini_api(topic, system_prompt)
            if response_json and 'candidates' in response_json:
                try:
                    text_content = response_json['candidates'][0]['content']['parts'][0]['text']
                    # The response is a string that needs to be parsed as JSON
                    parsed_results = json.loads(text_content)
                    print("Research complete. Found and parsed results.")
                    return parsed_results
                except (json.JSONDecodeError, KeyError) as e:
                    print(f"Failed to parse JSON response on attempt {attempt + 1}: {e}")
                    time.sleep(2 ** attempt)  # Exponential backoff
            else:
                print(f"Search failed on attempt {attempt + 1}. Retrying...")
                time.sleep(2 ** attempt)  # Exponential backoff
        
        print("Failed to get a valid response after multiple attempts.")
        return None

# Example usage (for testing purposes)
# if __name__ == "__main__":
#     # This part can be uncommented and run to test the agent independently.
#     agent = ResearchAgent()
#     results = agent.search_and_summarize("stable binary inorganic compound with a 1.5 eV bandgap")
#     if results:
#         print("\n--- Summary of Findings ---")
#         for item in results:
#             print(f"Title: {item.get('title', 'N/A')}")
#             print(f"Content: {item.get('content', 'N/A')}")
#             print(f"Source: {item.get('source', 'N/A')}")
#             print("-" * 20)
