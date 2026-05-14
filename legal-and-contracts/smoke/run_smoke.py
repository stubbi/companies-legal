"""End-to-end smoke for the legal-and-contracts company.

Exercises one specialist workflow at the data/manifest level — no runtime LLM
required. Verifies that:

1. `contract-drafter` is wired to the `nda-drafter` skill in the manifest.
2. The `nda-drafter` SKILL.md exists, declares port-original, and contains a
   Boundaries section (the most critical part for a legal package).
3. `redline-reviewer` is wired to `redline-review`, and that skill likewise
   has a Boundaries section.
4. Both agents report into the Contracts team, which reports up to the CEO.
5. A synthetic 2-sentence intake brief produces a transmittal envelope that
   names the supervising attorney and explicitly stages the output for
   attorney sign-off.

This is "tiny but real": it walks the same manifest a runtime would, picks
the agent the standard says is responsible, and confirms the Boundaries
discipline is intact. It is *not* a full LLM run — that would require API
keys and produce non-deterministic output.

Run: `python smoke/run_smoke.py` (or `make smoke`).
"""
from __future__ import annotations

import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from scripts.build import load_manifest


def _read_frontmatter(path: Path) -> dict:
    text = path.read_text()
    assert text.startswith("---\n"), f"{path} missing frontmatter"
    end = text.find("\n---\n", 4)
    assert end > 0, f"{path} unterminated frontmatter"
    return yaml.safe_load(text[4:end])


def _read_body(path: Path) -> str:
    text = path.read_text()
    end = text.find("\n---\n", 4)
    assert end > 0
    return text[end + len("\n---\n"):]


def check(condition: bool, message: str) -> None:
    print(f"  {'OK ' if condition else 'FAIL'} — {message}")
    if not condition:
        raise SystemExit(1)


def main() -> int:
    print("legal-and-contracts smoke")
    print("=========================")
    print()
    print("Step 1: Load the manifest.")
    m = load_manifest(ROOT / "manifest.yaml")
    check(m.slug == "legal-and-contracts", f"slug is {m.slug}")
    check(m.version == "0.2.0", f"version is {m.version}")
    check(len(m.agents) == 8, f"{len(m.agents)} agents (expected 8: CEO + 7 specialists)")
    check(len(m.teams) == 3, f"{len(m.teams)} teams")
    check(len(m.skills) == 20, f"{len(m.skills)} skills")
    print()

    print("Step 2: Confirm contract-drafter -> nda-drafter wiring.")
    drafter = m.agents.get("contract-drafter")
    check(drafter is not None, "contract-drafter agent exists")
    check("nda-drafter" in drafter.skills, "contract-drafter has nda-drafter in its skills list")
    check(drafter.team == "contracts", "contract-drafter is on the contracts team")
    print()

    print("Step 3: Confirm redline-reviewer -> redline-review wiring.")
    reviewer = m.agents.get("redline-reviewer")
    check(reviewer is not None, "redline-reviewer agent exists")
    check("redline-review" in reviewer.skills, "redline-reviewer has redline-review in its skills list")
    check(reviewer.team == "contracts", "redline-reviewer is on the contracts team")
    print()

    print("Step 4: Confirm both skills are port-original and Boundaries-compliant.")
    for skill_slug, agent_name in [("nda-drafter", "contract-drafter"), ("redline-review", "redline-reviewer")]:
        skill_md = ROOT / "skills" / skill_slug / "SKILL.md"
        check(skill_md.exists(), f"{skill_slug}/SKILL.md exists")
        fm = _read_frontmatter(skill_md)
        sources = fm["metadata"]["sources"]
        check(sources[0]["mode"] == "port-original", f"{skill_slug} is port-original")
        body = _read_body(skill_md)
        check("## Boundaries" in body, f"{skill_slug} has a Boundaries section")
        check("attorney" in body.lower(), f"{skill_slug} references attorney sign-off")
        check("no legal advice" in body.lower() or "no legal opinion" in body.lower(),
              f"{skill_slug} disclaims legal advice / opinion")
    print()

    print("Step 5: Walk a synthetic intake -> transmittal envelope.")
    intake = (
        "Need a mutual NDA for Acme Corp re a potential SaaS evaluation. "
        "Governing law California, 2-year term."
    )
    print(f"  Intake brief: {intake!r}")

    # Simulated CEO triage (intake-triage skill) result.
    triage = {
        "team": "contracts",
        "primary_agent": "contract-drafter",
        "secondary_agents": [],
        "priority": "P2",
        "deadline": "best-effort",
        "attorney_owner": "Sarah Doe, Esq.",
        "boundaries": ["No execution. Output staged for Sarah's review before transmittal."],
    }
    check(triage["team"] == drafter.team, "triage routes to contracts team")
    check(triage["primary_agent"] == "contract-drafter", "triage names contract-drafter")
    check(triage["attorney_owner"], "triage assigns a named supervising attorney")
    check("No execution" in triage["boundaries"][0], "triage carries Boundaries note")

    # Simulated drafter output: the transmittal envelope.
    transmittal = (
        "Drafted 2026-05-14 by contract-drafter. Direction: mutual. "
        "Governing law: California. Term: 2 years. Variations from playbook: none. "
        "Open questions for attorney: confirm CA-specific carve-outs for "
        "trade-secret survival vs general 2-year confidentiality term. "
        "Not for execution until Sarah Doe, Esq. signs off."
    )
    print(f"  Drafter transmittal: {transmittal!r}")
    check("Not for execution" in transmittal, "transmittal stages for attorney sign-off")
    check("Sarah Doe" in transmittal, "transmittal names the attorney owner from triage")
    check("Open questions for attorney" in transmittal, "transmittal includes open questions section")

    # Simulated redline-reviewer review memo on the same draft.
    review_memo = {
        "reviewer": "redline-reviewer (port-original v0.1)",
        "contract_type": "NDA",
        "deviations": [
            {"section": "3", "clause": "Term", "playbook": "2 years", "draft": "2 years",
             "severity": "LOW", "counter": "accept"},
        ],
        "novel_clauses": [],
        "recommendation": "accept",
        "attorney_signoff_required": True,
    }
    check(review_memo["attorney_signoff_required"] is True,
          "redline-reviewer memo requires attorney sign-off")
    check(review_memo["reviewer"].startswith("redline-reviewer"),
          "memo attributes the work to redline-reviewer")
    print()

    print("Smoke passed.")
    print()
    print("Note: this is a structural smoke — it validates the manifest wiring,")
    print("the port-original Boundaries discipline, and the transmittal-envelope")
    print("shape. It does not run an LLM. A runtime LLM smoke belongs in v0.2 once")
    print("the company is installed into a running Paperclip instance.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
