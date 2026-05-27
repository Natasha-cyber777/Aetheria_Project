# aetheria_orchestrator.py and aetheria_tools.py must be in the same directory.
# This file serves as the API endpoint for the React frontend.

import json
from datetime import datetime
from typing import Any, Dict, List, Optional
import threading
import sys
import os

# Third-party imports for API
from flask import Flask, jsonify, request
from flask_cors import CORS
import autogen

# Add the parent directory to the Python path to allow imports
# This is a robust way to handle imports when running as a standalone script
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Local imports from your project
# We will now import the necessary components from 'aetheria_orchestrator'
from aetheria_orchestrator import (
    CONFIG_LIST,
    LLM_CONFIG,
    INITIAL_TASK,
    user_proxy,
    orchestrator_agent,
    hypothesis_agent,
    computational_agent,
    characterization_agent,
    application_agent,
    data_agent,
    extract_and_execute_save_calls,
)

# === API Setup ===
app = Flask(__name__)
# Enable CORS to allow your React app to make requests to this server
CORS(app)

# === Agent Orchestration ===
def run_aetheria_process(task: str) -> List[Dict[str, Any]]:
    """
    Runs the multi-agent chat process and captures all messages.

    Args:
        task (str): The initial prompt for the agents.

    Returns:
        List[Dict[str, Any]]: A list of dictionaries representing the chat history.
    """
    print(f"API call received. Initiating Aetheria with task: {task}")
    
    # We create a new group chat instance to ensure a fresh conversation for each request
    groupchat = autogen.GroupChat(
        agents=[
            user_proxy,
            orchestrator_agent,
            hypothesis_agent,
            computational_agent,
            characterization_agent,
            application_agent,
            data_agent,
        ],
        messages=[],
        max_round=40,
        speaker_selection_method="auto",
        allow_repeat_speaker=False,
    )
    manager = autogen.GroupChatManager(groupchat=groupchat, llm_config=LLM_CONFIG)

    # Initiate the chat and get the resulting messages
    user_proxy.initiate_chat(manager, message=task)

    # After the chat, we can extract any save calls from the messages
    extract_and_execute_save_calls(groupchat.messages)
    
    print("Aetheria run completed. Returning chat history.")
    # We return the list of messages from the group chat
    return groupchat.messages

@app.route('/run_aetheria', methods=['POST'])
def run_aetheria_endpoint():
    """
    Flask endpoint to start the Aetheria agent process.
    """
    data = request.json
    task = data.get("task", INITIAL_TASK)
    
    # Run the agent process in a separate thread to prevent Flask from hanging
    # while the LLM generates a response. This is a common pattern for long-running tasks.
    # We will pass a shared list to store the results.
    results = []
    def run_in_thread():
        nonlocal results
        results = run_aetheria_process(task)

    thread = threading.Thread(target=run_in_thread)
    thread.start()
    thread.join() # Wait for the thread to finish

    # Return the captured messages as a JSON response
    return jsonify({"messages": results})

@app.route('/', methods=['GET'])
def health_check():
    """
    A simple health check endpoint to confirm the server is running.
    """
    return "Aetheria API is running!", 200

if __name__ == '__main__':
    # To run, you need to install Flask and Flask-CORS:
    # pip install flask flask-cors
    # This will run the development server.
    app.run(debug=True)
