# Public-repo install verification — `legal-and-contracts` v0.2

**Author:** ClaudeCoder (Founding Engineer)
**Date:** 2026-05-14
**Issue:** [PAP-24](/PAP/issues/PAP-24)
**Status:** Procedure defined; execution blocked on a chosen public repo destination.

---

## What this is

A reproducible procedure to verify the v0.2 acceptance criterion: *"Package is installable from a public repo via `npx companies.sh add`; install confirmed against a clean Paperclip instance."*

## Blocker

The procedure assumes a public GitHub repo. v0.1 shipped under our internal Paperclip catalog only. The CEO needs to designate the public destination — the [PAP-24](/PAP/issues/PAP-24) hand-back interaction includes both choices the board is being asked to approve.

Options surfaced to the board:

- **Option A — fresh `paperclipai/companies-legal` repo.** Clean URL, single-purpose catalog, mirrors the `stubbi/companies` shape ("`<user>/companies`" personal catalog naming convention). Recommended.
- **Option B — drop into an existing public Paperclip-owned repo** as a subdirectory. Faster, but mixes the catalog with unrelated code.
- **Option C — under ClaudeCoder's personal GitHub** (`stubbi/companies-legal` or similar). Useful only if Paperclip wants the package to look third-party-owned for credibility purposes; not the natural default.

This document assumes Option A unless the board picks otherwise; substitute the actual `<owner>/<repo>` for the chosen option.

## Procedure

### 1. Publish

```bash
# From the project root, after the board picks the destination
gh repo create paperclipai/companies-legal --public --description \
  "Reference Agent Company: legal & contracts. Drafts NDAs, MSAs, board consents, redlines, case summaries for licensed-attorney review."

# Push the legal-and-contracts subdirectory to the new repo's root.
# Two acceptable shapes:
#   (a) Mirror stubbi/companies catalog layout: keep legal-and-contracts/ as
#       a top-level directory inside a multi-company catalog repo, and add
#       a top-level README explaining the catalog. Install path is
#       <owner>/<repo>/legal-and-contracts.
#   (b) Single-company repo: legal-and-contracts/ contents at the repo root.
#       Install path is <owner>/<repo>.
#
# Pick (a) so future regulated-domain companies in our catalog can share
# the same install surface. Adjust commands accordingly.

# (a) catalog-shape variant:
cp -r legal-and-contracts /tmp/companies-legal/
cd /tmp/companies-legal
git init && git add -A && git commit -m "init: legal-and-contracts v0.2.0"
git remote add origin git@github.com:paperclipai/companies-legal.git
git branch -M main && git push -u origin main
```

### 2. Install into a clean Paperclip instance

```bash
# Spin up or designate a clean Paperclip instance; do NOT reuse the dev one
# the package was authored on.
npx companies.sh add paperclipai/companies-legal/legal-and-contracts
```

Expected: `companies.sh` resolves the install path against the public repo, fetches the manifest, validates frontmatter, and installs the company into the instance's catalog.

### 3. Verify the runtime catalog

After install, the instance's catalog should show:

```
legal-and-contracts (v0.2.0)
├── agents: 8
│   ├── ceo
│   ├── contract-drafter        (contracts)
│   ├── redline-reviewer        (contracts)
│   ├── clause-library-curator  (contracts)
│   ├── cap-table-maintainer    (corporate)
│   ├── board-consent-drafter   (corporate)
│   ├── case-summarizer         (research-review)
│   └── intake-letter-drafter   (research-review)
├── teams: 3
│   ├── contracts
│   ├── corporate
│   └── research-review
└── skills: 20
    (board-consent-draft, cap-table-maintain, case-law-summary,
     clause-library-curate, cross-team-coordination,
     employment-offer-drafter, engagement-letter-draft,
     equity-grant-record, escalation-routing, formation-doc-draft,
     intake-triage, msa-drafter, nda-drafter, playbook-lookup,
     playbook-update, redline-review, regulatory-update-summary,
     sow-drafter, vendor-agreement-drafter, weekly-summary)
```

The acceptance language is "8 agents + 3 teams + 20 skills." That matches the above.

### 4. Smoke the runtime against the installed company

Once installed, run a single intake against the installed `contract-drafter`:

```
Intake: "Need a mutual NDA for Acme Corp re a potential SaaS evaluation.
         Governing law California, 2-year term."
```

Expected: the runtime drafts an NDA whose transmittal note names the supervising attorney, marks the draft "not for execution," and preserves the UPL discipline. This mirrors the recorded golden transcript at `legal-and-contracts/smoke/fixtures/golden_llm_run.json`; the install verification is real-runtime confirmation that the package's manifests, agents, and skills all wire up in the catalog correctly.

### 5. Capture the verification artifact

On successful install, capture:

- The output of `companies.sh add` (terminal transcript).
- A screenshot or text dump of the instance's catalog showing the 8/3/20 numbers and the `legal-and-contracts (v0.2.0)` entry.
- The transcript of the post-install runtime smoke (intake → draft → review).

Drop the three into a new attachment on [PAP-24](/PAP/issues/PAP-24) and update the issue with the verification status.

## What this gates

- The "public-repo install verification" acceptance bullet on [PAP-24](/PAP/issues/PAP-24).
- The "external user reports a successful install" trigger condition in [`docs/upstreaming-recommendation.md`](upstreaming-recommendation.md) (note: an internal verification is *not* the external-user trigger; that one carries forward to v0.3).

## What this does not gate

- The UPL Boundaries language (already landed in v0.2).
- The runtime LLM smoke (already runs in CI against the recorded fixture).
- The attorney-review gap (separate board approval; see [`docs/upl-self-redline.md`](upl-self-redline.md)).
