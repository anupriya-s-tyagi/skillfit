"""
analyzer_aggregate.py
Aggregation version of the skill-gap analyzer.
Stage 1: single call, schema-enforced JSON output.

analyzer.py (the single-call version) stays untouched as the stable reference.
This file is built stage by stage:
    Stage 1 (this):    run_five_calls() -> for now, just confirm one clean JSON call works
    Stage 2 (next):     fire it 5x, dump raw results to disk
    Stage 3 (later):    match_and_aggregate() - the consensus logic
    Stage 4 (later):    render_report() - pretty output
"""

import json
from dotenv import load_dotenv
from google import genai
from google.genai import types

# ---- CONFIG ----
MODEL = "gemini-2.5-flash"
RAW_DUMP_PATH = "raw_runs.json"

load_dotenv()  # reads .env into environment, same as analyzer.py
client = genai.Client()  # now picks up GEMINI_API_KEY from env

# ---- SCHEMA ----
response_schema = {
    "type": "object",
    "properties": {
        "overall_fit": {"type": "string"},
        "checklist": {
            "type": "array",
            "items": {"type": "string"}
        },
        "assessment": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "requirement": {"type": "string"},
                    "status": {"type": "string", "enum": ["match", "gap"]},
                    "tier": {"type": "string"},
                    "reason": {"type": "string"}
                },
                "required": ["requirement", "status", "tier", "reason"]
            }
        },
        "learning_priorities": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "order": {"type": "integer"},
                    "skill": {"type": "string"},
                    "reason": {"type": "string"}
                },
                "required": ["order", "skill", "reason"]
            }
        },
        "summary": {"type": "string"}
    },
    "required": ["overall_fit", "checklist", "assessment", "learning_priorities", "summary"]
}


def call_gemini(prompt: str) -> dict:
    """One call to Gemini, schema-enforced. Returns parsed JSON (dict)."""
    response = client.models.generate_content(
        model=MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0.2,
            response_mime_type="application/json",
            response_schema=response_schema
        )
    )
    return json.loads(response.text)


def run_five_calls(prompt: str, n: int = 5) -> list[dict]:
    """
    Fires the same prompt n times, returns a list of parsed JSON objects.
    Stage 1 test: call this with n=1 first to confirm the schema works
    before spending calls on all 5.
    """
    results = []
    for i in range(n):
        print(f"Running call {i + 1}/{n}...")
        result = call_gemini(prompt)
        results.append(result)
    return results


def save_raw(results: list[dict], path: str = RAW_DUMP_PATH):
    """Dump raw results to disk so Stage 3 (matching) can be built
    without re-hitting the API every debug pass."""
    with open(path, "w") as f:
        json.dump(results, f, indent=2)
    print(f"Saved {len(results)} raw result(s) to {path}")


def load_raw(path: str = RAW_DUMP_PATH) -> list[dict]:
    with open(path, "r") as f:
        return json.load(f)


if __name__ == "__main__":
    # Paste your existing prompt here (same one from analyzer.py,
    # minus the now-redundant "return JSON formatted like..." instructions
    # -- but per the plan, leave it as-is for THIS first test).
    prompt = """PASTE YOUR CURRENT PROMPT HERE"""

    
     # --- Stage 2: fire 5 calls, save raw results to disk ---
    results = run_five_calls(prompt, n=5)
    save_raw(results)
    
    
    # --- Stage 1 test: just ONE call, confirm clean JSON comes back ---
    #result = call_gemini(prompt)
    #print(json.dumps(result, indent=2))

    # Once that looks right, switch to the real run:
    # results = run_five_calls(prompt, n=5)
    # save_raw(results)