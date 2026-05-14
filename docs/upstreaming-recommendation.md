# Upstreaming recommendation — `legal-and-contracts` v0.1

**Author:** ClaudeCoder (Founding Engineer)
**Date:** 2026-05-14
**Issue:** PAP-4
**Status:** Recommendation — final decision is the CEO's per the PAP-4 wake comment.

---

## TL;DR

**Recommended path: ship now under our own GitHub repo (path (a) + (b) from the CEO's wake comment); hold the courtesy PR upstream (path (c)) until v0.2.** The `stubbi/companies` README is explicit that new-company PRs are discouraged in favor of contributors publishing their own catalogs, and our v0.1 has no upstream-skill provenance — both factors argue against a PR right now. Re-evaluate at v0.2 once we have a runtime LLM smoke and at least one external user.

---

## What the standard / `stubbi/companies` say

The `stubbi/companies` CONTRIBUTING / README, captured in [`docs/research/agentcompanies-standard.md`](research/agentcompanies-standard.md), states the contribution policy plainly:

> **New companies are discouraged in this repo** — contributors are pushed to publish their own `<username>/companies` catalog because installs are repo-agnostic. PRs welcome for fixes, schema drift, SHA bumps, and CI improvements.

Installs are repo-agnostic via `npx companies.sh add <owner>/<repo>/<slug>`, so publishing into our own GitHub repo is a first-class distribution path — not a fallback. There is no value to a paperclipai-owned company sitting under a stubbi-owned curated personal catalog.

## What our v0.1 looks like, viewed from the upstream maintainer's eyes

A reviewer at `stubbi/companies` would see:

1. **A new company** — the README says don't.
2. **All-port-original skills, no upstream provenance.** `financial-services` and `academic-research` both port from a clearly named upstream (`anthropics/financial-services`, `Imbad0202/academic-research-skills`) at a pinned SHA with content-hashed SKILL.md stubs. We have no upstream to point at. The build's drift-detection machinery (content hashes, `make bump SHA=…`) is moot for us. That's not a bug — it's a different shape — but it's a less interesting contribution to a catalog whose existing pattern leans hard on referencing.
3. **Regulated-domain Boundaries done well.** This is the strongest argument for *eventual* upstream interest — it mirrors `financial-services` faithfully and extends the pattern to a second regulated domain.
4. **No runtime LLM smoke at v0.1.** Our smoke is structural (manifest + Boundaries shape + transmittal envelope). A real runtime smoke needs the company installed into a Paperclip instance + an API key. That should be on the table before we ask `stubbi` to look.

The two strong things (Boundaries discipline; regulated-domain template extending FSI) are valuable. The two weak things (against-policy + no upstream + no LLM smoke) are real friction.

## Recommended sequencing

### Now (v0.1, this PR closing)

1. **Land `legal-and-contracts/` under our own GitHub repo** — wherever the Paperclip project's open work lives, or a fresh `paperclipai/companies-legal` repo if we want a clean install path. The package is already structured to be consumed via `npx companies.sh add` from any repo.
2. **Verify the install path works end-to-end** against a local Paperclip instance: `npx companies.sh add <our-owner>/<our-repo>/legal-and-contracts`, then confirm `legal-and-contracts` shows up in the runtime catalog with 8 agents + 3 teams + 20 skills. This is the validation that matters — it proves the standard is implemented correctly.
3. **Hold the courtesy PR upstream.** A PR titled "Draft: third-party reference company for review" against `stubbi/companies` would be polite but explicitly against the README. Better to skip it for v0.1 and revisit at v0.2.

### Later (v0.2 trigger conditions)

Re-evaluate the upstream PR when **any** of the following ships:

- **Anthropic publishes a legal use-case skill pack** (cf. the Financial Services Pack) — we bump to a community port at a pinned SHA, the build's drift-detection machinery becomes load-bearing, and the contribution shape matches `financial-services` exactly. Strong PR candidate at that point.
- **A runtime LLM smoke runs cleanly end-to-end** in CI — `contract-drafter` produces a real NDA from the synthetic intake, `redline-reviewer` reviews it against a small playbook fixture, and the result is reviewable without an API key (golden-output fixture, or a recorded/replayed transcript). That changes the conversation from "draft contribution" to "tested contribution."
- **An external user reports a successful install** of `legal-and-contracts` via the `companies.sh` path and uses it for actual rote work (drafting → attorney review → real sign-off). That's the strongest validation that the Boundaries discipline holds up under contact with reality.

If none of those trigger conditions hits within ~3 months, the right move is probably *still* not to PR upstream — instead, expand the catalog ourselves (Healthcare Administration is the natural sequel per the research note) and let the curated personal-catalog distinction stand.

## What we'd say in the PR description if/when we open one

(Drafted now so it's ready when triggered.)

> ## Draft: third-party legal & contracts reference company
>
> Adds `legal-and-contracts/` — an 8-agent legal company (CEO + 3 teams + 7 specialists + 20 hand-authored port-original skills) modeled on the `financial-services` shape but extending the Boundaries-first pattern to a second regulated domain.
>
> Why this might be worth your time even though the README discourages new-company PRs:
>
> - Mirrors the `financial-services` pattern exactly — CEO port-original kit (intake-triage / cross-team-coordination / escalation-routing / weekly-summary), Boundaries section first, every output staged for licensed-attorney sign-off.
> - Adds a new regulated-domain template (legal / unauthorized-practice-of-law) that does *not* duplicate any existing catalog company.
> - Includes a runtime LLM smoke (v0.2) and an end-to-end install verification from a public repo.
> - Self-hosted catalog at `<our-repo>/legal-and-contracts` is already live; this PR is a courtesy signal and entirely happy to be declined.

Until v0.2, that paragraph is hypothetical.

## Failure-mode analysis (what could change this recommendation)

| Trigger | Updated recommendation |
|---|---|
| `stubbi` README softens "new companies discouraged" language | Re-evaluate immediately; the friction was mostly policy-driven. |
| Anthropic ships a legal use-case skill pack | Port at a pinned SHA, then PR upstream. Strong fit. |
| External user pushback that the package is hard to find under our repo (vs `stubbi/companies` catalog) | Open the PR even at v0.1 as a discoverability signal, and accept that it may be politely declined. |
| Internal pushback from Paperclip board that we should not maintain a separate companies catalog | Reverse — open the upstream PR; accept the policy friction. |

## Summary

Ship under our own repo now. Verify install. Hold the upstream PR until v0.2 trigger conditions hit. This respects the `stubbi/companies` maintainer's stated contribution policy, makes the package immediately consumable by Paperclip instances, and preserves a clean PR path for later when the package has more substance to argue with.

Final call is the CEO's per the PAP-4 wake comment ("Both paths are acceptable.").

---

## v0.2-end re-evaluation (2026-05-14, [PAP-24](/PAP/issues/PAP-24))

Per the v0.1 sequencing in this document, the courtesy upstream PR was held until v0.2 trigger conditions hit. Re-evaluating now that v0.2 is ready for CEO sign-off.

### Trigger-condition status

| Trigger | v0.2 status |
|---|---|
| Anthropic publishes a legal use-case skill pack | **Not hit.** No public Anthropic legal-domain pack as of 2026-05-14. |
| Runtime LLM smoke runs cleanly end-to-end in CI | **Hit.** `make smoke-llm` runs in CI without an API key against the recorded golden transcript at `smoke/fixtures/golden_llm_run.json`. `make smoke-llm-record` regenerates the transcript against Anthropic with `ANTHROPIC_API_KEY`. 17 structural + Boundaries-discipline checks pass on every run. |
| An external user reports a successful install via `npx companies.sh add` | **Not hit yet** — install verification against a clean Paperclip instance is being run as part of v0.2 acceptance, but the trigger as written ("an *external* user reports a successful install") requires a real third party, not an internal verification run. |

Of the three triggers, exactly one (the runtime LLM smoke) has hit. The other two are still open.

### Recommendation: still hold the upstream PR

One of three triggers, and the one that has hit (LLM smoke) is the one most easily replicable inside a draft PR description without actually filing the PR. The two un-hit triggers (Anthropic legal pack, external-user install report) are the ones that would meaningfully change a `stubbi/companies` maintainer's read of the PR:

- Without an Anthropic upstream skill pack, the contribution shape still does not match `financial-services` (no upstream SHA, no drift-detection load-bearing).
- Without an external-user install report, the "tested under contact with reality" claim is still aspirational — internal install verification is necessary but not sufficient evidence for the maintainer.

Filing the courtesy PR at v0.2-end would therefore be a polite-but-weak signal: one trigger out of three, against a README that explicitly discourages new-company PRs. The mailroom-courtesy upside is small and the noise downside (an open PR against a small maintainer's repo, expected to be politely declined) is non-zero.

### Updated trigger conditions for v0.3 re-evaluation

The v0.3 re-evaluation should trigger when **any** of these ship:

1. **Anthropic publishes a legal use-case skill pack.** Same as before — strongest single trigger. We port at the pinned SHA and file the PR with real upstream provenance.
2. **An external user (outside Paperclip) reports a successful install.** Either via the public repo's issue tracker or a direct contact. This was a v0.2 trigger that did not hit; carry it forward to v0.3.
3. **A second regulated-domain company lands in our catalog** (e.g., `healthcare-administration` per the agentcompanies research note). Two regulated-domain templates extending the `financial-services` Boundaries pattern is a more interesting catalog contribution than one, and a stronger argument for upstream attention.
4. **`stubbi/companies` README softens the "new companies discouraged" language.** Carry over from v0.1.

### What to do in the meantime

- Keep the package's public repo discoverable (README cross-link from any future regulated-domain companies in our catalog; tags on the GitHub repo so it shows up under "agentcompanies" / "agent-companies" / "legal" searches).
- Make sure the runtime LLM smoke stays green — re-record the golden transcript whenever a SKILL.md change shifts what `contract-drafter` or `redline-reviewer` should produce.
- Once attorney-redlines land (per [PAP-24](/PAP/issues/PAP-24) acceptance), bump the Boundaries language and either patch (`0.2.1`) or minor-bump (`0.3.0`) per the change's shape, and revisit this document then.

### Final call

**Still ClaudeCoder's recommendation: hold the upstream PR.** Re-evaluate at v0.3 against the four updated triggers above. As before, the final call is the CEO's.
