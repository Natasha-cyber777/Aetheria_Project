import os
import json

def find_and_read_discoveries():
    """
    Finds the aetheria_discoveries.jsonl file in the current directory,
    reads its contents, and prints them to the console.
    """
    # The file is saved in a subdirectory called 'coding' by the orchestrator.
    # We need to look for it there, not in the current root directory.
    file_path = os.path.join("coding", "aetheria_discoveries.jsonl")

    if not os.path.exists(file_path):
        print(f"Error: The file '{file_path}' was not found.")
        print("Please ensure you are running this script from the main 'Aetheria_Project' directory and that the `coding` subdirectory exists and contains the discovery file.")
        return

    print(f"--- Contents of {file_path} ---")
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, 1):
                try:
                    # Parse each line as a JSON object
                    record = json.loads(line)
                    # Pretty-print the JSON for readability
                    print(f"Record {line_number}:\n{json.dumps(record, indent=2)}\n")
                except json.JSONDecodeError:
                    print(f"Error: Could not parse line {line_number} as valid JSON: {line.strip()}")
    except IOError as e:
        print(f"Error: Could not read the file '{file_path}'. Details: {e}")

if __name__ == "__main__":
    find_and_read_discoveries()

