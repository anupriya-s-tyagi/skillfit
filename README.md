# SkillFit

**Know exactly where you stand for a role, before you apply.**

SkillFit compares your resume with a job description and returns a clear skill-gap report: what you already match, where the gaps are, and what is unclear. It also suggests what to learn first.

*Built as a hands-on AI product project: I owned the problem, the product decisions, the design and the testing, and built it with AI coding tools.*

<!-- Add a screenshot here: ![SkillFit analysis screen](docs/screenshot.png) -->

## The problem

Job descriptions are long and vague, and one reading of "do I fit?" is a guess. A single LLM call can give a different answer each time, so a person can't trust one run.

## How it works

1. You paste a resume and a job description.
2. The engine makes **5 independent Gemini calls** on the same input.
3. A reconciliation step merges them into one **consensus report**: matches, gaps and uncertain items.
4. The report shows an overall fit score, each match or gap with its strength, and learning priorities.

Using several independent runs and a consensus step cuts the variation you get from any single LLM answer.

## Product and quality decisions

- **Consensus over a single call:** five runs are reconciled so the output is stable.
- **Prompt-injection defence:** user text is wrapped in delimiter tags, with instructions repeated after it ("sandwich" pattern), so a resume or job description can't override the system prompt.
- **No over-merging:** the matching step keeps skills separate, and anything that fails validation is set aside and not silently deleted.
- **Gibberish check:** a cheap validity pre-check rejects nonsense input before any costly calls are made.
- **Severity calibration:** a stretch into an adjacent field is rated differently from a partial fit.
- **Cost controls:** an access code and a daily run cap keep API spend predictable.
- **Test suite:** `Runalltest_2007.py` runs 12 scenarios, including injection attempts, gibberish and mismatched roles.

## Tech

Python, Flask, Google Gemini API, HTML/CSS/JS (Jinja templates).

## Run it locally

```
pip install -r requirements.txt
```

Create a `.env` file (never commit it):

```
GEMINI_API_KEY=your_key_here
ACCESS_CODE=choose_a_code
MAX_DAILY_RUNS=20
```

Then start the app:

```
python app.py
```

## Project layout

| Path | What it is |
|---|---|
| `app.py` | Flask app and API routes |
| `analyzer_aggregate.py` | Main engine: five calls plus consensus |
| `templates/`, `static/` | Landing page and analysis screens |
| `Runalltest_2007.py` | 12-scenario test suite |
| `Design/` | Design reference mockups and handoff spec |

## What I'd do next

- Let users upload a PDF resume.
- Track which learning suggestions people act on.
- Compare the consensus approach against a single call on a fixed set of test cases.

## About

Built by Anupriya Tyagi as part of my AI Product Build Initiative.
