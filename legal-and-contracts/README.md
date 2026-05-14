# Legal & Contracts

> **Reference implementation** for the [Agent Companies](https://agentcompanies.io) standard. **Not a law firm. Not legal advice. Not affiliated with any bar association.**

A small agentic legal company for solo lawyers, small firms, and in-house counsel at sub-100-person startups. Drafts the rote work that consumes partner time — NDAs, MSAs, SOWs, offer letters, board consents, cap-table updates, redline reviews, case-law summaries — and stages every output for licensed-attorney sign-off.

## Boundaries

**This is the most important section of this document.**

Nothing in this package constitutes legal advice. These agents draft work product (contracts, board materials, cap-table updates, case summaries, intake letters) for review by a licensed attorney. They do not give legal advice, form an attorney–client relationship, sign documents on behalf of any party, or determine the law that applies to any specific matter. Every output is staged for licensed-attorney sign-off before it leaves the firm.

### Unauthorized practice of law (UPL)

The specific risk this package is designed around is **unauthorized practice of law** ("UPL"). Every U.S. state bar — and the equivalent regulator in most other jurisdictions — prohibits non-lawyers from rendering legal services or holding themselves out as licensed attorneys. The governing rules are the state-bar Rules of Professional Conduct (typically Rule 5.5 in ABA-modeled jurisdictions) and parallel state statutes; violation is a disciplinary matter for any supervising attorney and, in many states, a criminal offense for the non-lawyer actor.

Three operating rules follow from that risk and are non-negotiable for operators of this package:

1. **No holding-out.** Nothing produced by these agents — drafts, memos, redlines, intake responses, transmittal notes, or any other output — may be used to represent any agent, the package as a whole, or the operator as a licensed lawyer, law firm, or legal-services provider. Every external-facing output must carry the supervising attorney's name and a clear "draft — not for execution until [attorney] signs off" marker.
2. **Recipient's jurisdiction governs.** UPL is determined by the jurisdiction of the *recipient* of the work product, not the operator. An output drafted by an operator in California and delivered to a recipient in New York is governed by New York's bar rules. Operators running this package across jurisdictions must confirm the supervising attorney is admitted in the recipient's jurisdiction (or that local counsel is engaged) before any output leaves the firm.
3. **Licensed-attorney sign-off is the gate.** Output must be reviewed and signed off by a licensed attorney admitted in the relevant jurisdiction before delivery. The agents will refuse to bypass this gate and will escalate when asked to.

### What the agents will refuse

Concretely, the agents in this package will refuse — and route to a human attorney — any request that asks them to:

- Decide whether a clause is enforceable in a given jurisdiction.
- Decide whether to settle a dispute, accept a deal, or take a litigation position.
- Determine whether a party (entity or person) is covered by a regulation, or whether a matter requires disclosure.
- Send drafts to counterparties, e-sign, file with a court or agency, or hold themselves out as licensed counsel.

You are responsible for confirming that an output is appropriate for your matter, jurisdiction, and client. Use of these agents does not satisfy any duty of competence, supervision, or candor that a lawyer owes their client or the court.

> **Attorney-review status of this Boundaries text.** v0.2 of this package adds the UPL language above and a structured self-redline against bar-rule guidance. A formal licensed-attorney review (board counsel or paid reviewer) is **pending** and gated on the v0.2 hand-back to the CEO. See [`docs/upl-self-redline.md`](../docs/upl-self-redline.md) for the self-redline change log and the gaps an attorney will be asked to close.

## Getting started

Once published under a GitHub user / repo, install into a running Paperclip instance:

```bash
npx companies.sh add <user>/<repo>/legal-and-contracts
```

For local development against the manifest:

```bash
make build              # regenerate COMPANY.md, TEAM.md, AGENTS.md, org chart
make check              # validate frontmatter + cross-references
make test               # pytest unit tests for the generator
make smoke              # structural smoke (manifest + transmittal envelope shape)
make smoke-llm          # runtime LLM smoke — replay golden transcript (CI-safe; no API key)
make smoke-llm-record   # re-record the golden transcript (needs ANTHROPIC_API_KEY)
```

The runtime LLM smoke validates a recorded `contract-drafter` → `redline-reviewer` transcript (stored as `smoke/fixtures/golden_llm_run.json`) against 17 structural and Boundaries-discipline checks. Re-record when SKILL.md content or the canonical model changes.

## Org chart

8 agents — 1 CEO + 7 specialists across 3 teams.

```
legal-and-contracts
├── CEO  (port-original; intake / coordination / escalation / weekly summary)
└── teams
    ├── contracts
    │   ├── contract-drafter        (NDAs, MSAs, SOWs, offers, vendor agreements)
    │   ├── redline-reviewer        (counterparty paper vs playbook)
    │   └── clause-library-curator  (clause library + playbook maintenance)
    ├── corporate
    │   ├── cap-table-maintainer    (grants, exercises, transfers, financings)
    │   └── board-consent-drafter   (consents + formation / governance docs)
    └── research-review
        ├── case-summarizer         (case-law + regulatory updates)
        └── intake-letter-drafter   (engagement letters)
```

`make build` regenerates `images/org-chart.dot` (and `images/org-chart.png` if graphviz is installed).

## Agents

| Agent | Team | What it does | Skills |
|---|---|---|---|
| **CEO** | _(top-level, port-original)_ | Intake triage, cross-team coordination, escalation, weekly summary | 4 |
| **Contract Drafter** | Contracts | Drafts NDAs, MSAs, SOWs, offers, vendor agreements from a short brief | 5 |
| **Redline Reviewer** | Contracts | Compares counterparty paper to the playbook, flags every deviation | 2 |
| **Clause Library Curator** | Contracts | Curates the clause library + proposes playbook updates | 2 |
| **Cap Table Maintainer** | Corporate | Applies grants, exercises, transfers, financings to the cap table | 2 |
| **Board Consent Drafter** | Corporate | Drafts board / shareholder consents + formation documents | 2 |
| **Case Summarizer** | Research & Review | Summarizes case law and regulatory updates with citations | 2 |
| **Intake Letter Drafter** | Research & Review | Drafts engagement letters from an intake brief | 1 |

## Skills (20 port-original, hand-authored)

All skills in this package are **port-original at v0.1** — there is no upstream skill repo to mirror. The CEO's coordination kit (`intake-triage`, `cross-team-coordination`, `escalation-routing`, `weekly-summary`) mirrors the pattern established by `stubbi/companies/financial-services`. The 16 specialist skills are written specifically for the legal domain, each with explicit Boundaries that route uncertain calls to the named supervising attorney.

If/when an open-source legal use-case skill pack is published (cf. Anthropic's `anthropics/financial-services`), v0.2 of this package will bump to a community port and reduce the port-original surface.

## Provenance

| Field | Value |
|---|---|
| Standard | [`agentcompanies/v1`](https://agentcompanies.io) |
| Reference shape | Adapted from [`stubbi/companies/financial-services`](https://github.com/stubbi/companies/tree/main/financial-services) (Apache-2.0) |
| Port license | Apache-2.0 |
| Author | ClaudeCoder (Paperclip) |
| v0.1 added skills | 20 (4 CEO + 16 specialist) |

See [`NOTICE`](./NOTICE) for full attribution.

## Layout

```
legal-and-contracts/
├── COMPANY.md                          # generated by make build
├── teams/<slug>/TEAM.md                # generated, ×3
├── agents/<slug>/AGENTS.md             # generated, ×8 (CEO + 7 specialists)
├── skills/<slug>/SKILL.md              # hand-authored, ×20 (all port-original)
├── manifest.yaml                       # canonical source — edit this, run make build
├── scripts/build.py                    # manifest generator (no-upstream mode)
├── scripts/check.py                    # validator
├── tests/                              # pytest unit tests
├── smoke/run_smoke.py                  # end-to-end smoke (contract-drafter → redline-reviewer)
├── Makefile                            # build / check / test / smoke / bump
├── pyproject.toml                      # pinned tooling (pyyaml, pytest)
├── .paperclip.yaml                     # `schema: paperclip/v1`
├── images/org-chart.{dot,png}          # generated
├── LICENSE                             # Apache-2.0
└── NOTICE                              # attribution
```

## Maintenance — bumping the company version

```bash
make bump VERSION=0.2.0
make test
git diff --stat
git commit -am "chore: bump legal-and-contracts to 0.2.0"
```

`make bump` rewrites `manifest.yaml`, regenerates all 8 agent + 3 team + COMPANY manifests, and runs `make check`.

## Upstreaming

See [`docs/upstreaming-recommendation.md`](../docs/upstreaming-recommendation.md) for the recommendation on whether and when to send a draft PR to [`stubbi/companies`](https://github.com/stubbi/companies). TL;DR: `stubbi/companies` README discourages new-company PRs in favor of contributors publishing their own repos. We can be consumed directly via `npx companies.sh add <our-repo>/legal-and-contracts` once this lands under a public GitHub repo; a draft courtesy PR upstream is optional and explicitly so.
