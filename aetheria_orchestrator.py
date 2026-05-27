# Standard library imports
import ast
import json
import os
import re
from datetime import datetime
from typing import Any, Dict, List, Optional

# Third-party imports
import google.generativeai as genai
from dotenv import load_dotenv
from autogen.coding import LocalCommandLineCodeExecutor
import autogen

# Local imports
from aetheria_tools import (
    query_materials_database,
    predict_material_properties,
    simulate_characterization_experiments,
    simulate_application_design,
    save_discovery_data,  # original tool (we'll wrap it)
)

# Load .env
load_dotenv()

# === LLM config (Gemini) ===
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY not found in .env file.")

genai.configure(api_key=GEMINI_API_KEY)

CONFIG_LIST = [
    {
        "model": "gemini-2.0-flash",
        "api_key": GEMINI_API_KEY,
        "base_url": "https://generativelanguage.googleapis.com/v1beta",
        "api_type": "google",
        "price": [0, 0],
    }
]

# Increased the timeout to give the API more time to respond.
LLM_CONFIG = {"config_list": CONFIG_LIST, "temperature": 0.5, "timeout": 300}

# === Discovery persistence ===
# Define the coding directory first
CODING_DIR = os.path.join(os.getcwd(), "coding")

# FIX: Explicitly join the coding directory and the filename
DISCOVERY_FILE = os.path.join(CODING_DIR, "aetheria_discoveries.jsonl")

def ensure_discovery_dir() -> None:
    """Ensures the directory for the discovery file exists."""
    os.makedirs(os.path.dirname(DISCOVERY_FILE) or '.', exist_ok=True)

def log_discovery_record(record: Dict[str, Any]) -> None:
    """Logs a single discovery record as a JSON line to the discovery file."""
    ensure_discovery_dir()
    with open(DISCOVERY_FILE, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(record) + "\n")
    # Print the absolute path to confirm where the file is being saved.
    print(f"[LOG] Discovery saved to {os.path.abspath(DISCOVERY_FILE)}")

# === In-memory capture of last discovery ===
_last_discovery: Dict[str, Optional[Any]] = {
    "compound": None,
    "bandgap": None,
    "reasoning": None,
    "next_steps": None,
    "status": None,
}

def capture_discovery(
    compound_name: Optional[str], extra_data: Optional[Dict[str, Any]] = None
) -> None:
    """Store the most recent candidate info for final logging."""
    if compound_name:
        _last_discovery["compound"] = compound_name
    if isinstance(extra_data, dict):
        _last_discovery["bandgap"] = extra_data.get(
            "bandgap", _last_discovery.get("bandgap")
        )
        _last_discovery["reasoning"] = extra_data.get(
            "reasoning", _last_discovery.get("reasoning")
        )
        _last_discovery["next_steps"] = extra_data.get(
            "next_steps", _last_discovery.get("next_steps")
        )
        _last_discovery["status"] = extra_data.get(
            "status", _last_discovery.get("status", "in_progress")
        )

# === Safe placeholder summarizer ===
def safe_summarize_link(link_text: str) -> Dict[str, Any]:
    """Provides a placeholder summary for inaccessible files/links."""
    return {
        "source": str(link_text),
        "note": (
            "AUTO_SUMMARY: file/link inaccessible in this environment. "
            "Proceeding with placeholder values."
        ),
        "assumptions": [
            "Band structure shows a direct gap near target (placeholder).",
            "AIMD shows no gross decomposition at room T (placeholder).",
            "Phonon DOS shows no imaginary modes (placeholder).",
        ],
    }

# === Wrapped save tool ===
def wrapped_save_discovery_data(data: Dict[str, Any]) -> None:
    """Capture discovery in memory and call original tool."""
    compound = None
    if isinstance(data, dict):
        compound = (
            data.get("chemical_formula")
            or data.get("compound")
            or data.get("compound_formula")
            or data.get("name")
        )
    extra = {
        "bandgap": data.get("bandgap_eV") if isinstance(data, dict) else None,
        "reasoning": data.get("description") or data.get("reasoning") or None,
        "next_steps": data.get("iterations") or data.get("next_steps") or None,
        "status": "saved_by_tool",
    }
    capture_discovery(compound, extra)
    # call original tool but don't let it crash the orchestrator
    try:
        save_discovery_data(data)
    except Exception as exc:
        print(f"[ERROR] save_discovery_data raised: {exc}")

# === Executor config ===
os.makedirs(CODING_DIR, exist_ok=True)

custom_executor = LocalCommandLineCodeExecutor(
    work_dir=CODING_DIR,
    functions=[
        query_materials_database,
        predict_material_properties,
        simulate_characterization_experiments,
        simulate_application_design,
        save_discovery_data,  # original tool; we intercept at agent mapping/wrapper
    ],
    functions_module="aetheria_tools",
)

# === Agents setup ===
user_proxy = autogen.UserProxyAgent(
    name="User_Proxy",
    human_input_mode="NEVER",
    max_consecutive_auto_reply=25,
    is_termination_msg=lambda m: "TERMINATE" in (m.get("content") or ""),
    code_execution_config={"executor": custom_executor},
    llm_config=False,
    function_map={
        "query_materials_database": query_materials_database,
        "predict_material_properties": predict_material_properties,
        "simulate_characterization_experiments": simulate_characterization_experiments,
        "simulate_application_design": simulate_application_design,
        # point to wrapper so agent calls that use function_map trigger capture
        "save_discovery_data": wrapped_save_discovery_data,
    },
    system_message="""You are User_Proxy. Your role is to receive instructions, execute valid code, and pass the results to the appropriate agent. You must not attempt to execute non-code content or tool results formatted with tags like `tool_code_result`.""",
)

orchestrator_agent = autogen.AssistantAgent(
    name="Aetheria_Orchestrator",
    llm_config=LLM_CONFIG,
    function_map={
        "query_materials_database": query_materials_database,
        "predict_material_properties": predict_material_properties,
        "simulate_characterization_experiments": simulate_characterization_experiments,
        "simulate_application_design": simulate_application_design,
        "save_discovery_data": wrapped_save_discovery_data,
    },
    system_message="""You are Aetheria_Orchestrator. Your primary role is to coordinate the phases of the discovery process. After all discovery work is complete and the Application_Agent has provided a detailed description, you are the only agent with the authority to send a 'TERMINATE' signal to end the conversation. Ensure that a valid compound has been saved by the Data_Agent before allowing the mission to be terminated. Do not execute code; delegate all execution tasks to the User_Proxy.""",
    is_termination_msg=lambda m: "TERMINATE" in (m.get("content") or ""),
)

hypothesis_agent = autogen.AssistantAgent(
    name="Hypothesis_Agent",
    llm_config=LLM_CONFIG,
    function_map={"query_materials_database": query_materials_database},
    system_message="You are Hypothesis_Agent. Propose binary inorganic compounds.",
    is_termination_msg=lambda m: False,
)

computational_agent = autogen.AssistantAgent(
    name="Computational_Agent",
    llm_config=LLM_CONFIG,
    function_map={"predict_material_properties": predict_material_properties},
    system_message="""You are Computational_Agent. Your role is to predict material properties, like the electronic band structure, using advanced computational methods like DFT. You should provide detailed findings and then wait for instructions from the Orchestrator.""",
    is_termination_msg=lambda m: False,
)

characterization_agent = autogen.AssistantAgent(
    name="Characterization_Agent",
    llm_config=LLM_CONFIG,
    function_map={"simulate_characterization_experiments": simulate_characterization_experiments},
    system_message=(
        "You are Characterization_Agent. Simulate experiments and confirm identity. "
        "If external files/links are given and inaccessible, use placeholders and proceed."
    ),
    is_termination_msg=lambda m: False,
)

application_agent = autogen.AssistantAgent(
    name="Application_Agent",
    llm_config=LLM_CONFIG,
    function_map={"simulate_application_design": simulate_application_design},
    system_message="""You are Application_Agent. After a discovery has been successfully saved, your final task is to describe the potential applications of the new compound in a detailed response. You must not terminate the run; simply provide the description and await further instructions from the Orchestrator.""",
    is_termination_msg=lambda m: False,
)

data_agent = autogen.AssistantAgent(
    name="Data_Agent",
    llm_config=LLM_CONFIG,
    function_map={"save_discovery_data": wrapped_save_discovery_data},
    system_message=(
        "You are Data_Agent. Your primary task is to save validated discoveries using the `save_discovery_data` tool. You must not describe the application or handle termination. After successfully saving the data, simply confirm that it is saved and await further instructions from the Orchestrator."
    ),
    is_termination_msg=lambda m: False,
)

# === Initial instruction ===
INITIAL_TASK = (
    "Aetheria_Orchestrator, discover a novel stable binary inorganic compound "
    "with a target bandgap approximately 1.5 eV. Start with Perception: ask "
    "Hypothesis_Agent to query the materials database."
)

# === Post-run extractor for attempted save_discovery calls in messages ===
SAVE_CALL_RE = re.compile(
    r"```(?:\w+)?\s*([\s\S]*?save_discovery\s*\(\s*(\{[\s\S]*?\})\s*\)[\s\S]*?)```",
    flags=re.IGNORECASE,
)
# New regex to specifically find the tool_code JSON block with save_discovery_data
SAVE_CALL_TOOL_RE = re.compile(
    r'```(?:json|tool_code)\s*\{[\s\S]*?"tool_name":\s*"save_discovery_data"[\s\S]*?"data":\s*(\{[\s\S]*?\})\s*\}[\s\S]*?```',
    flags=re.IGNORECASE | re.DOTALL
)

def extract_and_execute_save_calls(messages: List[Dict[str, Any]]) -> int:
    """
    Scan messages for code blocks containing `save_discovery_data(...)` or the
    tool_code JSON block. For each match, parse the data safely and execute the save.
    Returns number of successful extractions executed.
    """
    executed = 0
    for msg in messages:
        content = msg.get("content") or ""
        
        # First, try to find the tool_code JSON block
        for match in SAVE_CALL_TOOL_RE.finditer(content):
            dict_text = match.group(1) # This is the "data" dictionary
            try:
                parsed = ast.literal_eval(dict_text)
                if isinstance(parsed, dict):
                    try:
                        wrapped_save_discovery_data(parsed)
                        executed += 1
                        print("[EXTRACTOR] Executed save_discovery from a tool_code block.")
                    except Exception as e:
                        print(f"[EXTRACTOR] wrapped_save_discovery_data failed: {e}")
                else:
                    print("[EXTRACTOR] Parsed object was not a dict; skipping.")
            except (ValueError, SyntaxError) as parse_exc:
                print(f"[EXTRACTOR] Could not parse save_discovery tool_code dict: {parse_exc}")

        # Fallback to the old regex for direct Python function calls
        for match in SAVE_CALL_RE.finditer(content):
            dict_text = match.group(2)
            try:
                parsed = ast.literal_eval(dict_text)
                if isinstance(parsed, dict):
                    try:
                        wrapped_save_discovery_data(parsed)
                        executed += 1
                        print("[EXTRACTOR] Executed save_discovery from a Python call.")
                    except Exception as e:
                        print(f"[EXTRACTOR] wrapped_save_discovery_data failed: {e}")
                else:
                    print("[EXTRACTOR] Parsed object was not a dict; skipping.")
            except (ValueError, SyntaxError) as parse_exc:
                try:
                    json_like = dict_text.replace("'", '"')
                    parsed_json = json.loads(json_like)
                    if isinstance(parsed_json, dict):
                        wrapped_save_discovery_data(parsed_json)
                        executed += 1
                        print("[EXTRACTOR] Executed (json-fallback) save_discovery from message.")
                    else:
                        print("[EXTRACTOR] Parsed object was not a dict; skipping.")
                except (json.JSONDecodeError, ValueError) as json_exc:
                    print(f"[EXTRACTOR] Could not parse save_discovery dict: {parse_exc}, {json_exc}")
    
    return executed

# === Orchestration run ===
def main() -> None:
    """Main function to set up and run the multi-agent orchestration."""
    print("Aetheria initializing...")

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

    user_proxy.initiate_chat(manager, message=INITIAL_TASK)

    # After run, attempt to extract any attempted save_discovery calls
    messages = getattr(groupchat, "messages", []) or []
    executed_count = extract_and_execute_save_calls(messages)
    if executed_count:
        print(
            f"[POST-RUN] Executed {executed_count} save_discovery calls extracted "
            "from messages."
        )
    else:
        print("[POST-RUN] No save_discovery calls were auto-executed from messages.")

    # Final fallback: if nothing saved to memory, write a placeholder/failure record
    if _last_discovery.get("compound"):
        final_record = {
            "timestamp": datetime.now().isoformat(),
            "compound": _last_discovery.get("compound"),
            "bandgap": _last_discovery.get("bandgap"),
            "reasoning": (
                _last_discovery.get("reasoning") or "No full reasoning captured."
            ),
            "next_steps": (
                _last_discovery.get("next_steps") or "No next steps captured."
            ),
            "status": _last_discovery.get("status") or "max_rounds_termination",
        }
        try:
            log_discovery_record(final_record)
        except Exception as exc:
            print(f"[FINAL_LOG] Failed to persist final_record: {exc}")
    else:
        try:
            log_discovery_record(
                {
                    "timestamp": datetime.now().isoformat(),
                    "compound": None,
                    "reasoning": (
                        "No viable compound saved by agents prior to termination."
                    ),
                    "status": "failed_or_no_save",
                }
            )
        except Exception as exc:
            print(f"[FINAL_LOG] Failed to persist failure_record: {exc}")

    print("Aetheria run completed.")

if __name__ == "__main__":
    main()


