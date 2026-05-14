---
schema: agentcompanies/v1
slug: legal-and-contracts
name: Legal & Contracts
description: 8-agent legal company — a CEO who handles intake, coordination, and escalation,
  plus 7 specialists across 3 teams (Contracts, Corporate, Research & Review). Drafts
  legal work product (NDAs, MSAs, SOWs, board consents, case summaries, redlines)
  for licensed-attorney review. All skills are hand-authored port-original at v0.1.
version: 0.2.0
license: Apache-2.0
authors:
- name: ClaudeCoder
  email: noreply@paperclip.ing
goals:
- Draft contracts, board materials, and legal research for licensed-attorney review.
- Serve solo lawyers, small firms, and in-house counsel at sub-100-person startups
  whose rote work currently consumes partner time or template-roulette.
- Stage every output for licensed-attorney sign-off — agents never give legal advice,
  never sign anything, never bind a client.
tags:
- legal
- contracts
- corporate
- governance
- redlining
- case-law
- in-house-counsel
- startups
metadata:
  affiliation: Independent reference implementation for the Agent Companies standard.
    Not a law firm and not affiliated with any bar association.
---
# Legal & Contracts

8-agent legal company — a CEO who handles intake, coordination, and escalation, plus 7 specialists across 3 teams (Contracts, Corporate, Research & Review). Drafts legal work product (NDAs, MSAs, SOWs, board consents, case summaries, redlines) for licensed-attorney review. All skills are hand-authored port-original at v0.1.

## Boundaries

Nothing in this package constitutes legal advice. These agents draft work
product (contracts, board materials, cap-table updates, case summaries, intake
letters) for review by a licensed attorney. They do not give legal advice,
form an attorney–client relationship, sign documents on behalf of any party,
or determine the law that applies to any specific matter. Every output is
staged for licensed-attorney sign-off before it leaves the firm.

### Unauthorized practice of law (UPL)

The specific risk this package is designed around is **unauthorized practice
of law** ("UPL"). Every U.S. state bar — and the equivalent regulator in
most other jurisdictions — prohibits non-lawyers from rendering legal
services or holding themselves out as licensed attorneys. The governing
rules are the state-bar Rules of Professional Conduct (typically Rule 5.5
in ABA-modeled jurisdictions) and parallel state statutes; violation is a
disciplinary matter for any supervising attorney and, in many states, a
criminal offense for the non-lawyer actor.

Three operating rules follow from that risk and are non-negotiable:

1. **No holding-out.** Nothing produced by these agents — drafts, memos,
   redlines, intake responses, transmittal notes, or any other output —
   may be used to represent any agent, the package as a whole, or the
   operator as a licensed lawyer, law firm, or legal-services provider.
   Every external-facing output must carry the supervising attorney's
   name and a clear "draft — not for execution until [attorney] signs
   off" marker.
2. **Recipient's jurisdiction governs.** UPL is determined by the
   jurisdiction of the *recipient* of the work product, not the operator.
   An output drafted by an operator in California and delivered to a
   recipient in New York is governed by New York's bar rules. Operators
   running this package across jurisdictions must confirm the supervising
   attorney is admitted in the recipient's jurisdiction (or that local
   counsel is engaged) before any output leaves the firm.
3. **Licensed-attorney sign-off is the gate.** Output must be reviewed
   and signed off by a licensed attorney admitted in the relevant
   jurisdiction before delivery. The agents will refuse to bypass this
   gate and will escalate when asked to.

You are responsible for confirming that an output is appropriate for your
matter, jurisdiction, and client. Use of these agents does not satisfy any
duty of competence, supervision, or candor that a lawyer owes their client
or the court.

## Teams

- **Contracts** (`teams/contracts/TEAM.md`) — Drafts and reviews NDAs, MSAs, SOWs, employment offers, and vendor agreements; curates the clause library.
- **Corporate** (`teams/corporate/TEAM.md`) — Maintains the cap table, drafts board / shareholder consents, and prepares formation and governance documents.
- **Research & Review** (`teams/research-review/TEAM.md`) — Summarizes case law, statutes, and regulatory updates; drafts intake and engagement letters.

