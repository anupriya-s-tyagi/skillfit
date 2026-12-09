"""
test_render.py
Standalone test for render_report() - uses mock consensus data
(taken from your last successful Stage 3 run) so you can test
Stage 4's formatting without touching the API or your quota.
"""

from analyzer_aggregate import render_report

# This is the real consensus output from your last successful run
mock_consensus = {
    "consensus_requirements": [
        {
            "canonical_requirement": "SQL proficiency",
            "match_tier": "Strong",
            "match_count": 5,
            "gap_count": 0,
            "seen_in_runs": 5,
            "consensus_status": "match"
        },
        {
            "canonical_requirement": "Data analysis skills",
            "match_tier": "Partial",
            "match_count": 5,
            "gap_count": 0,
            "seen_in_runs": 5,
            "consensus_status": "match"
        },
        {
            "canonical_requirement": "Stakeholder communication (implied for PM role)",
            "match_tier": "Strong",
            "match_count": 1,
            "gap_count": 0,
            "seen_in_runs": 1,
            "consensus_status": "match"
        },
        {
            "canonical_requirement": "A/B testing experience",
            "gap_tier": "Critical",
            "match_count": 0,
            "gap_count": 5,
            "seen_in_runs": 5,
            "consensus_status": "gap"
        },
        {
            "canonical_requirement": "Roadmap planning experience",
            "gap_tier": "Critical",
            "match_count": 0,
            "gap_count": 5,
            "seen_in_runs": 5,
            "consensus_status": "gap"
        },
        {
            "canonical_requirement": "Experience with product analytics tools (e.g., Amplitude, Mixpanel)",
            "gap_tier": "Important",
            "match_count": 0,
            "gap_count": 5,
            "seen_in_runs": 5,
            "consensus_status": "gap"
        }
    ]
}

if __name__ == "__main__":
    report = render_report(mock_consensus, n_runs=5)
    print(report)