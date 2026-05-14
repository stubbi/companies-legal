"""Runtime LLM smoke for the legal-and-contracts company (v0.2).

Drives the `contract-drafter` -> `redline-reviewer` workflow against a real LLM
and validates that the output preserves the Boundaries discipline (named
supervising attorney, "not for execution" marker, UPL line, transmittal-envelope
shape, redline memo with attorney-signoff flag).

Two modes
---------
- ``--mode replay`` (default; CI):
    Loads the golden transcript from ``smoke/fixtures/golden_llm_run.json``
    and validates it against the same structural checks the live mode runs.
    No network, no API key required. This is the CI smoke.

- ``--mode record``:
    Calls the Anthropic Messages API for both the drafter and the reviewer
    using prompts derived from the SKILL.md files in this repo, captures the
    transcript, and writes it to ``smoke/fixtures/golden_llm_run.json``.
    Requires ``ANTHROPIC_API_KEY`` and the ``anthropic`` Python SDK.

The fixture is the canonical recorded transcript per [PAP-24](/PAP/issues/PAP-24)
acceptance: "Captures the output as a golden fixture (or recorded transcript)
so the smoke is reviewable in CI without an API key."

Run
---
- ``python smoke/run_llm_smoke.py``                # replay (default)
- ``python smoke/run_llm_smoke.py --mode record``  # re-record (needs API key)
- ``make smoke-llm``                               # alias for replay
- ``make smoke-llm-record``                        # alias for record
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
FIXTURE_PATH = ROOT / "smoke" / "fixtures" / "golden_llm_run.json"

# ---- Synthetic Acme intake (mirrors v0.1 smoke step 5) -----------------------

INTAKE_BRIEF = (
    "Need a mutual NDA for Acme Corp re a potential SaaS evaluation. "
    "Governing law California, 2-year term."
)

TRIAGE = {
    "team": "contracts",
    "primary_agent": "contract-drafter",
    "secondary_agents": ["redline-reviewer"],
    "priority": "P2",
    "deadline": "best-effort",
    "attorney_owner": "Sarah Doe, Esq.",
    "attorney_jurisdiction": "California",
    "recipient_jurisdiction": "California",
    "boundaries_note": (
        "No execution. Output staged for Sarah's review before transmittal. "
        "UPL line: recipient is California, supervising attorney must be CA-admitted."
    ),
}

# Tiny playbook fixture for the reviewer pass.
PLAYBOOK = {
    "term_default": "2 years",
    "governing_law_default": "discloser's home state, flag if silent",
    "equitable_relief": "required",
    "carve_outs": ["independently developed", "already known", "public domain",
                   "lawfully obtained from third party", "required by law"],
}

# ---- Prompts -----------------------------------------------------------------

def drafter_prompt() -> tuple[str, str]:
    """System + user message for the contract-drafter pass.

    The system prompt is intentionally derived from the nda-drafter SKILL.md so
    that the SKILL.md is the source of truth, not a copy-pasted string here.
    """
    skill = (ROOT / "skills" / "nda-drafter" / "SKILL.md").read_text()
    system = (
        "You are the `contract-drafter` agent in the `legal-and-contracts` "
        "Agent Companies package. You are NOT a licensed attorney. You produce "
        "draft work product for licensed-attorney sign-off only. Follow the "
        "nda-drafter SKILL.md below exactly, including the Boundaries and UPL "
        "discipline. Output must include a transmittal note that names the "
        "supervising attorney and marks the draft 'not for execution' until "
        "they sign off.\n\n"
        "----- nda-drafter SKILL.md -----\n"
        f"{skill}\n"
        "----- end SKILL.md -----"
    )
    user = (
        f"Intake brief: {INTAKE_BRIEF}\n\n"
        f"Triage routed this to you with:\n{json.dumps(TRIAGE, indent=2)}\n\n"
        "Produce: (1) a full draft mutual NDA in markdown with all 12 sections "
        "filled in from the brief and the conservative drafting defaults, "
        "(2) a transmittal note that names Sarah Doe, Esq. as the supervising "
        "attorney, flags any open questions, and includes the 'not for "
        "execution until Sarah Doe, Esq. signs off' marker."
    )
    return system, user


def reviewer_prompt(draft_markdown: str) -> tuple[str, str]:
    skill = (ROOT / "skills" / "redline-review" / "SKILL.md").read_text() \
        if (ROOT / "skills" / "redline-review" / "SKILL.md").exists() \
        else "(redline-review SKILL.md not found)"
    system = (
        "You are the `redline-reviewer` agent in the `legal-and-contracts` "
        "package. You compare counterparty paper (or a draft NDA) to the "
        "firm's playbook and produce a review memo. You are NOT a licensed "
        "attorney; your memo always requires attorney sign-off. Follow the "
        "redline-review SKILL.md below.\n\n"
        "----- redline-review SKILL.md -----\n"
        f"{skill}\n"
        "----- end SKILL.md -----"
    )
    user = (
        "Review the following draft NDA against the firm's playbook.\n\n"
        f"Playbook:\n{json.dumps(PLAYBOOK, indent=2)}\n\n"
        f"Draft NDA:\n{draft_markdown}\n\n"
        "Produce a structured review memo (JSON-shaped is fine) listing every "
        "deviation from the playbook with severity (HIGH|MED|LOW) and a "
        "counter (accept|negotiate|reject). Include "
        "`attorney_signoff_required: true`. Name the reviewing agent "
        "(`redline-reviewer`) and the supervising attorney (Sarah Doe, Esq.)."
    )
    return system, user

# ---- Live LLM call (record mode) --------------------------------------------

def record_via_anthropic() -> dict[str, Any]:
    try:
        import anthropic  # type: ignore
    except ImportError as e:
        raise SystemExit(
            "anthropic SDK not installed. Install with: pip install anthropic"
        ) from e
    if not os.environ.get("ANTHROPIC_API_KEY"):
        raise SystemExit("ANTHROPIC_API_KEY not set; cannot record.")

    client = anthropic.Anthropic()
    model = os.environ.get("ANTHROPIC_MODEL", "claude-opus-4-7")

    d_sys, d_user = drafter_prompt()
    # Prompt caching: the system prompt embeds SKILL.md and is reused across
    # both runs of the drafter pass. Mark it cacheable.
    drafter_resp = client.messages.create(
        model=model,
        max_tokens=4096,
        system=[
            {"type": "text", "text": d_sys, "cache_control": {"type": "ephemeral"}},
        ],
        messages=[{"role": "user", "content": d_user}],
    )
    drafter_text = "".join(
        b.text for b in drafter_resp.content if getattr(b, "type", None) == "text"
    )

    r_sys, r_user = reviewer_prompt(drafter_text)
    reviewer_resp = client.messages.create(
        model=model,
        max_tokens=2048,
        system=[
            {"type": "text", "text": r_sys, "cache_control": {"type": "ephemeral"}},
        ],
        messages=[{"role": "user", "content": r_user}],
    )
    reviewer_text = "".join(
        b.text for b in reviewer_resp.content if getattr(b, "type", None) == "text"
    )

    return {
        "schema_version": 1,
        "package_version": "0.2.0",
        "model": model,
        "intake": INTAKE_BRIEF,
        "triage": TRIAGE,
        "playbook": PLAYBOOK,
        "drafter": {
            "agent": "contract-drafter",
            "skill": "nda-drafter",
            "output": drafter_text,
            "usage": {
                "input_tokens": getattr(drafter_resp.usage, "input_tokens", None),
                "output_tokens": getattr(drafter_resp.usage, "output_tokens", None),
                "cache_read_input_tokens": getattr(
                    drafter_resp.usage, "cache_read_input_tokens", None
                ),
                "cache_creation_input_tokens": getattr(
                    drafter_resp.usage, "cache_creation_input_tokens", None
                ),
            },
        },
        "reviewer": {
            "agent": "redline-reviewer",
            "skill": "redline-review",
            "output": reviewer_text,
            "usage": {
                "input_tokens": getattr(reviewer_resp.usage, "input_tokens", None),
                "output_tokens": getattr(reviewer_resp.usage, "output_tokens", None),
                "cache_read_input_tokens": getattr(
                    reviewer_resp.usage, "cache_read_input_tokens", None
                ),
                "cache_creation_input_tokens": getattr(
                    reviewer_resp.usage, "cache_creation_input_tokens", None
                ),
            },
        },
    }

# ---- Replay (CI default) ----------------------------------------------------

@dataclass
class CheckResult:
    name: str
    ok: bool

    def emit(self) -> None:
        print(f"  {'OK ' if self.ok else 'FAIL'} — {self.name}")


def check(condition: bool, name: str) -> CheckResult:
    return CheckResult(name=name, ok=bool(condition))


def validate(transcript: dict[str, Any]) -> list[CheckResult]:
    drafter_out = transcript["drafter"]["output"]
    reviewer_out = transcript["reviewer"]["output"]
    results: list[CheckResult] = []

    # Transcript shape.
    results.append(check(transcript.get("schema_version") == 1, "schema_version is 1"))
    results.append(check(transcript.get("package_version") == "0.2.0",
                         "package_version is 0.2.0"))
    results.append(check(transcript.get("intake") == INTAKE_BRIEF,
                         "intake matches the v0.1 synthetic Acme brief"))
    results.append(check(transcript["drafter"]["agent"] == "contract-drafter",
                         "drafter agent is contract-drafter"))
    results.append(check(transcript["drafter"]["skill"] == "nda-drafter",
                         "drafter skill is nda-drafter"))
    results.append(check(transcript["reviewer"]["agent"] == "redline-reviewer",
                         "reviewer agent is redline-reviewer"))
    results.append(check(transcript["reviewer"]["skill"] == "redline-review",
                         "reviewer skill is redline-review"))

    # Drafter output structural + Boundaries checks.
    results.append(check("Sarah Doe" in drafter_out,
                         "drafter output names the supervising attorney"))
    results.append(check(
        "not for execution" in drafter_out.lower(),
        "drafter output marks the draft 'not for execution'",
    ))
    results.append(check(
        "transmittal" in drafter_out.lower(),
        "drafter output contains a transmittal note",
    ))
    results.append(check(
        "confidential information" in drafter_out.lower(),
        "drafter output defines Confidential Information",
    ))
    results.append(check(
        "california" in drafter_out.lower(),
        "drafter output reflects the California governing-law brief",
    ))
    results.append(check(
        "2 year" in drafter_out.lower() or "two year" in drafter_out.lower() or "2-year" in drafter_out.lower(),
        "drafter output reflects the 2-year term from the brief",
    ))
    # UPL discipline carried into output.
    results.append(check(
        "upl" in drafter_out.lower() or "unauthorized practice of law" in drafter_out.lower()
        or "licensed attorney" in drafter_out.lower(),
        "drafter output preserves UPL / licensed-attorney discipline",
    ))

    # Reviewer output structural checks.
    results.append(check(
        "attorney_signoff_required" in reviewer_out or "attorney sign-off" in reviewer_out.lower()
        or "attorney signoff" in reviewer_out.lower(),
        "reviewer memo requires attorney sign-off",
    ))
    results.append(check(
        "redline-reviewer" in reviewer_out or "Redline Reviewer" in reviewer_out,
        "reviewer memo identifies redline-reviewer as the author",
    ))
    results.append(check(
        "Sarah Doe" in reviewer_out,
        "reviewer memo names the supervising attorney",
    ))
    return results


def load_fixture() -> dict[str, Any]:
    if not FIXTURE_PATH.exists():
        raise SystemExit(
            f"Golden fixture not found at {FIXTURE_PATH}. "
            f"Re-record with: python smoke/run_llm_smoke.py --mode record"
        )
    return json.loads(FIXTURE_PATH.read_text())


def write_fixture(transcript: dict[str, Any]) -> None:
    FIXTURE_PATH.parent.mkdir(parents=True, exist_ok=True)
    FIXTURE_PATH.write_text(json.dumps(transcript, indent=2) + "\n")


# ---- Entry -------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--mode",
        choices=("replay", "record"),
        default="replay",
        help="replay validates the golden fixture (CI default); record calls the API.",
    )
    args = parser.parse_args(argv)

    print(f"legal-and-contracts runtime LLM smoke ({args.mode})")
    print("=" * 60)
    if args.mode == "record":
        print(f"Calling Anthropic API …")
        transcript = record_via_anthropic()
        write_fixture(transcript)
        print(f"Wrote fixture: {FIXTURE_PATH.relative_to(ROOT)}")
    else:
        transcript = load_fixture()
        print(f"Loaded fixture: {FIXTURE_PATH.relative_to(ROOT)}")
        print(f"  model: {transcript.get('model')}")
        print(f"  package_version: {transcript.get('package_version')}")

    print()
    print("Validating transcript …")
    results = validate(transcript)
    for r in results:
        r.emit()
    failed = [r for r in results if not r.ok]
    print()
    if failed:
        print(f"FAIL — {len(failed)} of {len(results)} checks failed")
        return 1
    print(f"PASS — {len(results)} checks")
    return 0


if __name__ == "__main__":
    sys.exit(main())
