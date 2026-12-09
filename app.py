"""
app.py
SkillFit — Flask backend.

Serves the custom frontend and exposes a single API endpoint that wraps
skill_gap_analyzer.run_full_analysis(). Includes two safety measures
required before this is ever shared as a public link:

  1. Access code gate — requests must include a code matching
     ACCESS_CODE in .env, so only people you've actually shared the
     code with can trigger an analysis (each one costs real API money).
  2. Daily usage cap — a simple on-disk counter limits total analyses
     per day (MAX_DAILY_RUNS in .env), so a burst of clicks (accidental
     or not) can't produce an unbounded bill.

Run with:
    python app.py
Then open http://localhost:5000 in a browser.
"""

import os
import json
from datetime import date
from pathlib import Path
from flask import Flask, request, jsonify, render_template
from dotenv import load_dotenv

from skill_gap_analyzer import run_full_analysis, PROMPT_TEMPLATE

load_dotenv()

ACCESS_CODE = os.environ.get("ACCESS_CODE", "")
MAX_DAILY_RUNS = int(os.environ.get("MAX_DAILY_RUNS", "20"))
USAGE_FILE = Path(__file__).parent / "usage_log.json"

app = Flask(__name__)

# ---- Tier weights, mirrors the same logic used in the Streamlit version ----
TIER_WEIGHT = {
    "Strong": 1.0, "Critical": 1.0,
    "Partial": 0.66, "Important": 0.66,
    "Weak": 0.33, "Nice-to-have": 0.33,
}


def compute_fit_score(confident_entries: list[dict]) -> int:
    numerator, denominator = 0.0, 0.0
    for e in confident_entries:
        tier = e.get("match_tier") or e.get("gap_tier") or "Partial"
        weight = TIER_WEIGHT.get(tier, 0.5)
        denominator += weight
        if e["consensus_status"] == "match":
            numerator += weight
        elif e["consensus_status"] == "mixed":
            numerator += weight * 0.5
    if denominator == 0:
        return 0
    return round(100 * numerator / denominator)


def _load_usage() -> dict:
    if USAGE_FILE.exists():
        try:
            return json.loads(USAGE_FILE.read_text())
        except (json.JSONDecodeError, OSError):
            pass
    return {}


def _check_and_increment_usage() -> tuple[bool, int]:
    """Returns (allowed, remaining_today). Resets the counter each new day."""
    usage = _load_usage()
    today = str(date.today())
    count = usage.get(today, 0)
    if count >= MAX_DAILY_RUNS:
        return False, 0
    usage = {today: count + 1}  # drop old dates, only today matters
    USAGE_FILE.write_text(json.dumps(usage))
    return True, MAX_DAILY_RUNS - (count + 1)


@app.route("/")
def index():
    return render_template("landing.html")


@app.route("/app")
def analysis_page():
    return render_template("analysis.html")


@app.route("/api/analyze", methods=["POST"])
def analyze():
    data = request.get_json(silent=True) or {}
    code = data.get("access_code", "")
    user_skills = data.get("skills", "")
    job_description = data.get("job_description", "")

    if not ACCESS_CODE:
        return jsonify({"status": "error", "message": "Server misconfigured — no access code set."}), 500
    if code != ACCESS_CODE:
        return jsonify({"status": "error", "message": "Incorrect access code."}), 401

    allowed, remaining = _check_and_increment_usage()
    if not allowed:
        return jsonify({
            "status": "error",
            "message": "Daily analysis limit reached. Please try again tomorrow."
        }), 429

    result = run_full_analysis(user_skills, job_description)

    if result["status"] != "ok":
        return jsonify({"status": result["status"], "message": result["message"], "remaining_today": remaining})

    consensus = result["consensus"]
    entries = consensus.get("consensus_requirements", [])
    flagged = consensus.get("flagged_requirements", [])

    confident = [e for e in entries if e["seen_in_runs"] >= 2]
    low_confidence = [e for e in entries if e["seen_in_runs"] == 1]
    matches = [e for e in confident if e["consensus_status"] == "match"]
    gaps = [e for e in confident if e["consensus_status"] == "gap"]
    mixed = [e for e in confident if e["consensus_status"] == "mixed"]

    score = compute_fit_score(confident)

    return jsonify({
        "status": "ok",
        "score": score,
        "overall_fit": consensus.get("consensus_overall_fit", ""),
        "matches": sorted(matches, key=lambda x: -x["seen_in_runs"]),
        "gaps": sorted(gaps, key=lambda x: -x["seen_in_runs"]),
        "mixed": mixed,
        "low_confidence": low_confidence,
        "flagged": flagged,
        "learning_priorities": sorted(
            consensus.get("consensus_learning_priorities", []),
            key=lambda x: x["order"]
        ),
        "n_runs": 5,
        "remaining_today": remaining,
        "assessed_prompt": PROMPT_TEMPLATE.format(
            user_skills=user_skills, job_description=job_description
        ),
    })


if __name__ == "__main__":
    if not ACCESS_CODE:
        print("WARNING: ACCESS_CODE is not set in .env — the analyze endpoint will refuse all requests.")
    app.run(debug=True, port=5000)
