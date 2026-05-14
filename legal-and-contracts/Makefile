.PHONY: build check test bump clean smoke smoke-llm smoke-llm-record

PYTHON ?= python3

build:
	$(PYTHON) -m scripts.build

check:
	$(PYTHON) -m scripts.check

test:
	$(PYTHON) -m pytest -v

# Structural smoke (no LLM): manifest + Boundaries + transmittal-envelope shape.
smoke:
	$(PYTHON) smoke/run_smoke.py

# Runtime LLM smoke — CI default: validates the recorded golden transcript.
# No API key required.
smoke-llm:
	$(PYTHON) smoke/run_llm_smoke.py --mode replay

# Re-record the golden transcript by calling the Anthropic API. Requires
# ANTHROPIC_API_KEY. Overwrites smoke/fixtures/golden_llm_run.json.
smoke-llm-record:
	$(PYTHON) smoke/run_llm_smoke.py --mode record

# Update the version in manifest.yaml, then rebuild + recheck.
# Usage: make bump VERSION=<new-semver>
bump:
	@test -n "$(VERSION)" || (echo "ERROR: pass VERSION=<new-semver>" >&2; exit 1)
	sed -i.bak -E 's/^(version: ).*/\1$(VERSION)/' manifest.yaml
	rm manifest.yaml.bak
	$(MAKE) build
	$(MAKE) check

clean:
	rm -rf COMPANY.md teams/*/TEAM.md agents/*/AGENTS.md images/
