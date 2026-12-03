"""The Experiment page's rule 2 and the showcase's card 02 (director 2026-11-27, after STATUS 5ce5f25): every piece is
dated by the later of its composition and first publication. Design's gate on bf606af: at 320 the rule ended with
"are removed." alone on its last line; its last three words are bound with no-break spaces."""
import json
from pathlib import Path

from studio import experiment

ROOT = Path(__file__).resolve().parents[1]
LATER = "Every piece is dated by the later of two years: when it was composed and when it was first published."


def test_rule_two_states_the_later_year_and_keeps_its_end_together():
    title, body, how, src = experiment.RULES[1]
    assert title == "Nothing after the line." and body.startswith(LATER)
    assert body.endswith("symbols, are removed.")


def test_the_showcase_card_says_the_same():
    site = json.loads((ROOT / "showcase/site.json").read_text(encoding="utf-8"))
    bodies = []

    def walk(o):
        if isinstance(o, dict):
            if isinstance(o.get("body"), str):
                bodies.append(o["body"])
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(site)
    assert any(b.startswith(LATER) for b in bodies)
    assert not any("composed or first published" in b for b in bodies)
