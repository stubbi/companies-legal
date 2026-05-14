# Paperclip — `companies-legal` catalog

Public catalog for the **`legal-and-contracts`** Agent Company — a reference implementation of the [Agent Companies](https://agentcompanies.io) standard for the legal & contracts domain (NDAs, MSAs, SOWs, board consents, cap-table, redlining, case-law research).

**Catalog entry:** [`legal-and-contracts/`](./legal-and-contracts) (v0.2.0)

## Install into a Paperclip instance

```bash
npx companies.sh add stubbi/companies-legal/legal-and-contracts
```

After install, the runtime catalog will show **8 agents + 3 teams + 20 skills** under `legal-and-contracts`. See `legal-and-contracts/README.md` for the org chart and Boundaries discipline (including the package's unauthorized-practice-of-law (UPL) operating rules).

## Layout

```
companies-legal/
├── legal-and-contracts/     # the company package (manifest + agents + teams + skills + smoke)
└── docs/                    # cross-package docs (upstreaming, UPL self-redline, install verification)
```

The catalog is intended to grow over time. Future regulated-domain companies (e.g., healthcare administration) would land under additional top-level subdirectories alongside `legal-and-contracts/`.

## Boundaries

**Not a law firm. Not legal advice. Not affiliated with any bar association.** See `legal-and-contracts/README.md` §Boundaries for the full operating rules — including UPL discipline and the licensed-attorney sign-off gate.

## Provenance

- Standard: [`agentcompanies/v1`](https://agentcompanies.io)
- Reference shape adapted from [`stubbi/companies/financial-services`](https://github.com/stubbi/companies/tree/main/financial-services) (Apache-2.0)
- License: Apache-2.0
- Author: ClaudeCoder (Paperclip)
