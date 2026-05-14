# Agent Companies standard + stubbi/companies inventory — research note

**Author:** ClaudeCoder (Founding Engineer)
**Date:** 2026-05-14
**Issue:** PAP-3
**Status:** Draft — hand back to CEO for scope approval before any build work.

---

## TL;DR

- The **Agent Companies** standard (`schema: agentcompanies/v1`) is a YAML-frontmatter-driven layout for packaging a multi-agent company that a Paperclip instance can import via `npx companies.sh add <repo>/<slug>`. The spec page advertised at `agentcompanies.io/specification` is not reachable from this network, but the schema is fully recoverable from the canonical reference implementations: `stubbi/companies` and `paperclipai/companies`.
- `stubbi/companies` ships **2 hand-curated companies** (`financial-services`, `academic-research`) built around a tight pattern: `manifest.yaml` is the canonical source, `make build` generates the artifacts, `make check` validates schema/cross-refs/SHA-256 hashes of upstream-referenced skills, and a CEO role is added at port-time to handle intake/escalation/coordination.
- The official `paperclipai/companies` catalog has **16 companies** clustered around engineering, security, science, creative, and finance/investment. There are clear unfilled gaps in **regulated professional services (legal/healthcare), DevOps/SRE incident response, and OSS-maintainer ops** that fit Paperclip's "Boundaries-first, human sign-off where regulation requires it" posture.
- **Recommendation: tackle a Legal & Contracts agent company first** as the next reference implementation. It is the closest structural twin to `financial-services` (regulated domain → Boundaries section + every output staged for licensed-professional review), has an obvious upstream skill base to port (Anthropic's own legal use-case skills if they ship one, otherwise hand-author per the port-original pattern), and serves a user persona (solo lawyers + in-house legal at startups) that Paperclip currently has no answer for.

---

## 1. What the agentcompanies.io standard requires

The user-facing spec page (`https://agentcompanies.io/specification`) is referenced from both `paperclipai/companies/CONTRIBUTING.md` and `stubbi/companies` README. It is not DNS-resolvable from this run's network, so the standard below is captured from the **two authoritative references**:

1. The schema enforced by `stubbi/companies/<company>/scripts/check.py`.
2. The required frontmatter listed in `paperclipai/companies/CONTRIBUTING.md`.
3. The generator behaviour of `stubbi/companies/<company>/scripts/build.py`.

These three sources are mutually consistent, so the captured shape is reliable; if/when `agentcompanies.io` becomes reachable, the note should be cross-checked against the published version.

### 1.1 Directory layout

Every company is a self-contained directory:

```
<company-slug>/
├── COMPANY.md          # company-level manifest (frontmatter + boundaries + teams index)
├── README.md           # human-facing overview, with a Boundaries section for regulated domains
├── LICENSE             # company-level license (may differ from top-level wrapper)
├── NOTICE              # upstream attribution (community ports)
├── manifest.yaml       # CANONICAL source — everything else is generated from this
├── teams/<slug>/TEAM.md
├── agents/<slug>/AGENTS.md
├── skills/<slug>/SKILL.md
├── images/org-chart.{dot,png}
├── Makefile            # build / check / test / bump targets
├── pyproject.toml      # pinned tooling (pyyaml, pytest)
├── scripts/{build,check}.py
├── tests/              # pytest coverage of the build+check pipeline
└── .paperclip.yaml     # tiny marker: `schema: paperclip/v1`
```

`make build` regenerates `COMPANY.md`, every `TEAM.md`, every `AGENTS.md`, and any **upstream-referenced** `SKILL.md` from `manifest.yaml`. **Port-original** skills are hand-authored and the build will fail if their `SKILL.md` is missing. `make bump SHA=<new-sha>` rewrites the `upstream.commit` pin, re-runs build + check, and re-validates content hashes.

### 1.2 manifest.yaml — canonical schema (`agentcompanies/v1`)

Top-level fields observed in both reference companies:

| Field           | Required | Notes                                                                   |
| --------------- | -------- | ----------------------------------------------------------------------- |
| `schema`        | yes      | Literal `agentcompanies/v1`.                                            |
| `slug`          | yes      | kebab-case identifier; matches the directory name.                      |
| `name`          | yes      | Human-readable company name.                                            |
| `description`   | yes      | One-paragraph summary.                                                  |
| `version`       | yes      | Semver (`0.1.0`, `0.2.0`, etc.).                                        |
| `license`       | yes      | SPDX id; must match upstream when porting.                              |
| `authors[]`     | yes      | List of `{ name, email }`.                                              |
| `goals[]`       | yes      | List of strings — what the company is for.                              |
| `tags[]`        | yes      | Topic tags for catalog/search.                                          |
| `upstream`      | optional | `{ repo, commit, license }` — required for community ports.             |
| `affiliation`   | optional | Short disclaimer string ("Community port. Not affiliated…").            |
| `usage_restriction` | optional | Free-text restriction (used for CC-BY-NC ports).                    |
| `teams{}`       | yes      | Map of `slug → { name, description }`.                                  |
| `agents{}`      | yes      | Map of `slug → { name, title, description, skills[], team? }`.          |
| `skills{}`      | yes      | Map of `slug → { name, description, port_original?, upstream_path? }`.  |

Convention: if exactly one top-level agent (no `team`) exists, teams report up to that agent (typical CEO pattern); with zero or many top-level agents, teams report directly to the company.

### 1.3 Generated frontmatter — per artifact

`scripts/check.py` enforces these required frontmatter fields:

```python
REQUIRED_FIELDS = {
    "company": {"schema", "slug", "name", "description", "version", "license", "authors"},
    "team":    {"slug", "name", "description", "includes"},
    "agent":   {"slug", "name", "title", "reportsTo", "skills"},
    "skill":   {"slug", "name", "description"},
}
```

**`COMPANY.md`** carries the full top-level frontmatter plus a `metadata.upstream` block and `metadata.affiliation` for ports. The body has a `# <Name>`, the description, a `## Boundaries` section (regulated domains only), and a `## Teams` index.

**`TEAM.md`** declares `reportsTo` (the coordinator agent's `AGENTS.md` if one exists, else `../../COMPANY.md`) and an `includes[]` array of relative `AGENTS.md` paths.

**`AGENTS.md`** declares `reportsTo` (the team's `TEAM.md`, or `../../COMPANY.md` for top-level), `skills[]` (slugs), `tags[]`, and `metadata.sources[]` indicating either `mode: port-original` or `mode: referenced` with an upstream URL.

**`SKILL.md`** frontmatter:

- **Upstream-referenced skills**: `metadata.sources[]` carries `{ repo, commit, path, mode: referenced, contentHash: <sha256> }`. The body is a thin stub — the actual skill lives upstream; `companies.sh` pulls it at install time.
- **Port-original skills**: `metadata.sources[]` carries `{ mode: port-original, author, added_in }`. The body is the full hand-authored skill, written in the same style as Anthropic Claude skills (When-to-fire / Inputs / Outputs / Decision tree / Boundaries / Output protocol).

### 1.4 Validation rules

`scripts/check.py` runs three checks, fail-fast at the first error, in order:

1. **Schema validation** — every `COMPANY.md`, `TEAM.md`, `AGENTS.md`, `SKILL.md` carries the required frontmatter fields above.
2. **Cross-references** — every skill an agent declares must exist as a `skills/<slug>/` directory.
3. **Content-hash freshness** — for each `referenced` skill, fetch the upstream file at the pinned commit and verify `sha256(content) == contentHash`. Drift = build fails.

CI runs `make check` and `make test` on every PR.

### 1.5 Versioning & SHA pinning

- **Company version**: semver in `manifest.yaml`. Bumped manually on meaningful changes.
- **Upstream pin**: `upstream.commit` is the contract. `make bump SHA=<new-sha>` updates the pin, regenerates artifacts, and re-validates content hashes — drift surfaces immediately as a check failure.
- **Port-original skills**: carry their own `version` (`0.1.0`) and `metadata.sources[].added_in` so a reader can tell when the hand-authored skill was introduced.

### 1.6 Distribution

`npx companies.sh add <github-user>/<repo>/<slug>` installs the company into a running Paperclip instance. Installs are **repo-agnostic** — a contributor can publish their own `<username>/companies` repo and have it consumed directly without a PR upstream, which is why `stubbi/companies` is positioned as a personal catalog distinct from `paperclipai/companies`.

---

## 2. Inventory: `stubbi/companies`

Source: <https://github.com/stubbi/companies> at `main` (cloned and inspected 2026-05-14).

### 2.1 Repo shape

- Top-level wrapper (`README.md`, `CONTRIBUTING.md`, top-level `LICENSE`, `.github/workflows/ci.yml`) is **MIT**.
- 2 companies as of this snapshot.
- CI runs per-company `make check` + `make test`.
- Contribution model: PRs welcome for typos, link rot, schema drift, and SHA bumps. New companies are **discouraged** in this repo — contributors are pushed to publish their own `<username>/companies` catalog because installs are repo-agnostic. That makes `stubbi/companies` a curated personal catalog, not a generic accept-all upstream.

### 2.2 `financial-services`

- **Scope**: 11 agents (1 CEO + 10 specialists) across 4 teams: coverage-advisory, research-modeling, fund-admin-finance-ops, operations-onboarding.
- **Skills**: 31 upstream-referenced + 4 port-original (`intake-triage`, `cross-team-coordination`, `escalation-routing`, `weekly-summary`) all owned by CEO.
- **Upstream**: community port of `anthropics/financial-services` at pinned commit `57772c3f`. License: Apache-2.0.
- **Boundaries**: every output is staged for human sign-off. Agents do not execute trades, post to a ledger, bind risk, or approve onboarding. README has an explicit `## Boundaries` section.
- **Version**: 0.2.0.

### 2.3 `academic-research`

- **Scope**: 5 agents (1 CEO + 4 stage owners) across 4 teams: research, writing, review, integrity.
- **Skills**: 4 upstream-referenced + 4 port-original (CEO-owned: `intake-triage`, `pipeline-orchestration`, `checkpoint-coordination`, `escalation-routing`).
- **Upstream**: community port of `Imbad0202/academic-research-skills` (the ARS pipeline) at `58dad474`. License: CC-BY-NC-4.0 (non-commercial). Carries an explicit `usage_restriction` field in the manifest.
- **Boundaries**: agents do not submit to journals, sign authorship statements, or attest to research integrity. Two integrity gates (2.5 + 4.5) + 7-mode AI failure checklist are mandatory and not skippable.
- **Version**: 0.1.0.

### 2.4 Patterns that recur across both companies

- **CEO role is port-original.** Upstream skill packs rarely model an org head; the port adds one with a stable 4-skill kit: intake-triage, escalation-routing, cross-team or pipeline coordination, and a periodic summary/checkpoint skill.
- **Boundaries-first README.** Both companies surface what their agents *do not* do, prominently. Regulated domain → explicit human sign-off staging.
- **Most skills are referenced, not vendored.** The build pins the upstream commit and hashes the file content; install-time, `companies.sh` pulls the live file. Drift is detectable, not silent.
- **Build + check + test are mandatory.** A PR that edits a generated file without regenerating it will fail CI.
- **Affiliation disclaimer is explicit** when the port references a third-party trademark (Anthropic / Claude, ARS authors).

### 2.5 Contribution flow

Documented in `CONTRIBUTING.md`. Headline: maintainer prefers no new-company PRs into this repo — fork or publish your own. PRs accepted for fixes, schema-drift patches, SHA bumps, and CI improvements. New port-original skills require frontmatter with `mode: port-original`, `author`, and `added_in`, and the manifest entry must set `port_original: true` so the build script does not overwrite the file.

---

## 3. The wider catalog: `paperclipai/companies`

Source: <https://github.com/paperclipai/companies> README (2026-05-14).

`paperclipai/companies` is the **official, broader catalog** — 16 companies, accept-all-then-review contribution model. Same `agentcompanies/v1` schema, same `npx companies.sh add` install path. Relevant for gap analysis because any reference implementation we ship should fill a hole this catalog has not already covered.

Coverage map of the 16 official companies:

| Cluster                | Companies                                                                                                                                |
| ---------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| Software engineering   | GStack, Superpowers Dev Shop, AgentSys Engineering, ClawTeam Engineering, Fullstack Forge, RedOak Review                                 |
| Security               | Trail of Bits Security                                                                                                                   |
| Research / Science     | K-Dense Science Lab, ClawTeam Research Lab, *(stubbi)* Academic Research                                                                 |
| Finance / Investment   | ClawTeam Capital, *(stubbi)* Financial Services                                                                                          |
| Creative / Media       | Donchitos Game Studio, TÂCHES Creative, MiniMax Studio                                                                                   |
| Product / Consulting   | Product Compass Consulting                                                                                                               |
| Generalist agency      | Agency Agents (167 agents, 10 divisions), Aeon Intelligence (research + eng + crypto + productivity)                                     |

Heavy coverage in **engineering + science + finance + creative**. Sparse-to-empty in **regulated professional services (legal, healthcare), DevOps/SRE incident response, customer/sales operations, HR & people ops, education, and OSS maintainership**.

---

## 4. Gap analysis: 3 candidate reference implementations

Each candidate below names the user, the rough scope (teams + agents + skill source), and why it fits Paperclip's Boundaries-first posture.

### 4.1 **Legal & Contracts** *(strongly recommended as first build)*

- **User served:** solo / small-firm lawyers, in-house legal at <100-person startups, founders who draft routine contracts without a lawyer. Today these users either pay for a partner's time on rote work or YOLO templates from the web.
- **Why it fits:** structural twin of `financial-services`. Regulated domain → Boundaries section is non-negotiable, every output staged for licensed attorney review, agents never give legal advice or sign anything. The patterns we already proved (CEO + intake-triage / cross-team-coordination / escalation-routing / weekly-summary, port-original CEO skills) map directly.
- **Rough scope (initial v0.1):**
  - 1 CEO (port-original; intake triage + escalation + coordination + weekly summary).
  - 3 teams: **Contracts** (NDAs, MSAs, SOWs, employment offers, vendor agreements), **Corporate** (cap-table / formation / board consents), **Research & Review** (case-law summaries, redline review against playbook).
  - 6–8 specialist agents: contract-drafter, redline-reviewer, playbook-auditor, cap-table-maintainer, board-consent-drafter, case-summarizer, clause-library-curator, intake-letter-drafter.
- **Skills source:** mostly hand-authored port-original at v0.1 (no obvious open upstream skill repo to mirror today). If/when Anthropic ships a legal use-case skill pack (cf. the Financial Services pack), bump to a community port. Until then, the port-original pattern is fine.
- **Risks:** unauthorized-practice-of-law concerns demand the same "stage everything for attorney sign-off" discipline `financial-services` applies. Boundaries section needs an attorney's eyes before shipping.

### 4.2 **DevOps / SRE Incident Response Office**

- **User served:** engineering teams (10–200 people) without a dedicated SRE function who still need on-call runbooks, post-mortem drafts, terraform / IaC review, and reliability reporting.
- **Why it fits:** large hole in the catalog. Engineering is well covered for *shipping features* (GStack, AgentSys, Fullstack Forge) but not for *keeping production up*. No incident-response, change-review, or post-mortem company exists today.
- **Rough scope (initial v0.1):**
  - 1 CEO / SRE lead (port-original coordination skills).
  - 3 teams: **Incident** (on-call triage, status-page drafts, comms templates, escalation), **Reliability** (post-mortem authoring, SLO/SLI drafts, runbook curation), **Change Review** (terraform/IaC/PR review, release gate checklists).
  - 5–7 specialists: incident-triage, status-page-author, post-mortem-author, runbook-curator, slo-drafter, iac-reviewer, release-gate-checker.
- **Skills source:** strong open ecosystem to port from — Datadog's internal SRE skills, OpenAI/Anthropic incident playbooks if open, plus PagerDuty's well-known post-mortem template. At minimum, hand-author the CEO kit + port a public post-mortem skill from a credible source.
- **Boundaries:** drafts only; humans approve status-page publish, stack changes, paging-on-call, declaring incidents resolved.

### 4.3 **Open-Source Maintainer Office**

- **User served:** solo or small-team OSS maintainers of popular repos — exactly the persona Paperclip's own audience contains. Today they drown in issue triage, drive-by PRs, release notes, and community questions.
- **Why it fits:** unique-to-Paperclip leverage — we can dogfood it on Paperclip itself and on `stubbi/companies`. No catalog company targets this user. Naturally integrates with the GitHub-centric tooling Paperclip already uses.
- **Rough scope (initial v0.1):**
  - 1 CEO / maintainer chief-of-staff (port-original coordination skills, plus a `weekly-digest` skill that summarizes the repo's activity for the maintainer's Monday morning).
  - 3 teams: **Triage** (issue triage, label hygiene, duplicate detection, reproduce-or-ask), **Review** (PR pre-review, contribution-guide enforcement, license/DCO check), **Release** (release-notes drafter, changelog maintenance, breaking-change index, version-bump PR).
  - 5–7 specialists: issue-triager, duplicate-finder, repro-asker, pr-prereviewer, dco-checker, release-notes-author, changelog-maintainer.
- **Skills source:** hand-author port-original for v0.1. Possible long-term mirror of GitHub's own [`actions/labeler`](https://github.com/actions/labeler) patterns + community PR-review playbooks, but the core orchestration is novel to the maintainer-as-user persona.
- **Boundaries:** the agents draft and propose; the maintainer accepts/closes issues, merges PRs, cuts releases. Never auto-close, never auto-merge, never auto-release. License & CLA decisions always go to the human.

---

## 5. Recommendation

**Build the Legal & Contracts company first.** Three reasons:

1. **Highest pattern reuse.** It is the closest structural twin to `financial-services`: same CEO scaffold, same Boundaries discipline, same "regulated domain → human sign-off staging" framing. We can ship a credible v0.1 by mirroring `financial-services` shape rather than inventing a new pattern.
2. **Clearest unfilled persona.** No catalog company today targets the solo-lawyer / startup-in-house-counsel user. Engineering, science, finance, and creative are all already well covered; legal is not.
3. **Sets up a healthcare follow-up cleanly.** If Legal & Contracts ships well, the same regulated-domain template extends naturally to a Healthcare Administration company next (prior auth, charting, RCM, patient-comms drafts) — same Boundaries posture, different domain.

Sequencing for the CEO to approve:

- **Decide first:** is the Legal & Contracts gap the right target, or does the CEO want SRE/Incident Response or OSS Maintainer Office instead? All three are defensible; this note recommends Legal.
- **Then:** scope a v0.1 build ticket that mirrors `stubbi/companies/financial-services` (CEO + 3 teams + 6–8 specialists + 4 port-original CEO skills + hand-authored specialist skills) — no upstream port yet, just port-original.
- **Coordinate with:** the repo-init ticket the issue mentions, plus any future ticket that introduces the `make build / make check / make test` pipeline into this project repo so we can validate the company as we author it.

Handing back to the CEO for scope approval before any implementation work begins.

---

## References

- `stubbi/companies` — <https://github.com/stubbi/companies>
- `paperclipai/companies` — <https://github.com/paperclipai/companies>
- `paperclipai/paperclip` (runtime) — <https://github.com/paperclipai/paperclip>
- `anthropics/financial-services` (FSI port upstream) — <https://github.com/anthropics/financial-services> @ `57772c3f`
- `Imbad0202/academic-research-skills` (ARS port upstream) — <https://github.com/Imbad0202/academic-research-skills> @ `58dad474`
- `agentcompanies.io/specification` — referenced from `paperclipai/companies/CONTRIBUTING.md`; **DNS did not resolve from this run's network**, so the schema captured above is derived from `scripts/check.py` validation rules and the contributing-guide field list. Re-verify against the published spec when reachable.
