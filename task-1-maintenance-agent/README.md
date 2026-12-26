# Task 1: Intelligent Maintenance Agent

## Run

    pip install -r requirements.txt
    cp .env.example .env                 # Windows: copy .env.example .env
    python main.py "Motor is overheating and smells of burning"
    python main.py --file sample_inputs/complaints.txt
    python main.py                       # interactive
    python main.py --list                # show stored records

## Test

    python -m pytest

Tests use a fake LLM, so they need no key or internet.

## Files

| File | Responsibility |
| --- | --- |
| `main.py` | Command line and workflow |
| `classifier.py` | LLM classification with keyword-rule fallback |
| `prompt.py` | Category and priority definitions given to the LLM |
| `models.py` | Pydantic models that validate every result |
| `database.py` | SQLite table, insert and read |

## How it works

1. The complaint goes to the LLM, which is asked for JSON.
2. Pydantic rejects any category or priority outside the allowed values.
3. If there is no key, the call fails or the reply is invalid, keyword rules
   are used. `classified_by` records which method produced each result.
4. The result is saved with a parameterised query and printed as JSON.

## Sample output


`sample_outputs/llm_output.txt` holds LLM results and
`sample_outputs/rule_based_output.txt` holds the keyword-rule fallback.

## Limitation

Keyword rules do not understand meaning. "The machine suddenly stopped working"
is `Unknown` / `High`: it names no fault, but the equipment is down.
