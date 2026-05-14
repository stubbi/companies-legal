"""Build script for the Legal & Contracts Agent Company package.

Generates COMPANY.md, TEAM.md, AGENTS.md plus the org-chart from the canonical
manifest.yaml. SKILL.md files are hand-authored port-original — the build only
verifies their existence and never overwrites them.

Unlike `stubbi/companies/financial-services`, this package has no upstream
skill source; all skills are port-original. The `upstream` and `affiliation`
manifest blocks are therefore optional.
"""
from __future__ import annotations

import shutil
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parent.parent


@dataclass
class Author:
    name: str
    email: str


@dataclass
class Upstream:
    repo: str
    commit: str
    license: str


@dataclass
class Team:
    name: str
    description: str


@dataclass
class Agent:
    name: str
    title: str
    description: str
    skills: list[str]
    team: str | None = None  # None = top-level (reports to company)


@dataclass
class Skill:
    name: str
    description: str
    port_original: bool = False


@dataclass
class Manifest:
    schema: str
    slug: str
    name: str
    description: str
    version: str
    license: str
    authors: list[Author]
    goals: list[str]
    tags: list[str]
    teams: dict[str, Team]
    agents: dict[str, Agent]
    skills: dict[str, Skill]
    upstream: Upstream | None = None
    affiliation: str | None = None


def load_manifest(path: Path) -> Manifest:
    raw: dict[str, Any] = yaml.safe_load(path.read_text())
    upstream = Upstream(**raw["upstream"]) if raw.get("upstream") else None
    return Manifest(
        schema=raw["schema"],
        slug=raw["slug"],
        name=raw["name"],
        description=raw["description"],
        version=raw["version"],
        license=raw["license"],
        authors=[Author(**a) for a in raw["authors"]],
        goals=list(raw["goals"]),
        tags=list(raw["tags"]),
        upstream=upstream,
        affiliation=raw.get("affiliation"),
        teams={k: Team(**v) for k, v in raw["teams"].items()},
        agents={k: Agent(**v) for k, v in raw["agents"].items()},
        skills={k: Skill(**v) for k, v in raw["skills"].items()},
    )


def _frontmatter(data: dict[str, Any]) -> str:
    return "---\n" + yaml.safe_dump(data, sort_keys=False, allow_unicode=True) + "---\n"


BOUNDARIES_BODY = """\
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
or the court."""


def emit_company(m: Manifest, out_path: Path) -> None:
    fm: dict[str, Any] = {
        "schema": m.schema,
        "slug": m.slug,
        "name": m.name,
        "description": m.description,
        "version": m.version,
        "license": m.license,
        "authors": [{"name": a.name, "email": a.email} for a in m.authors],
        "goals": m.goals,
        "tags": m.tags,
    }
    metadata: dict[str, Any] = {}
    if m.upstream is not None:
        metadata["upstream"] = {
            "repo": m.upstream.repo,
            "commit": m.upstream.commit,
            "license": m.upstream.license,
        }
    if m.affiliation is not None:
        metadata["affiliation"] = m.affiliation
    if metadata:
        fm["metadata"] = metadata

    body_lines = [
        f"# {m.name}",
        "",
        m.description,
        "",
        "## Boundaries",
        "",
        BOUNDARIES_BODY,
        "",
        "## Teams",
        "",
    ]
    for slug, team in m.teams.items():
        body_lines.append(f"- **{team.name}** (`teams/{slug}/TEAM.md`) — {team.description}")
    body_lines.append("")
    out_path.write_text(_frontmatter(fm) + "\n".join(body_lines) + "\n")


def team_coordinator(m: Manifest) -> str | None:
    top_level = [s for s, a in m.agents.items() if a.team is None]
    return top_level[0] if len(top_level) == 1 else None


def emit_teams(m: Manifest, teams_root: Path) -> None:
    team_agents: dict[str, list[str]] = {t: [] for t in m.teams}
    for agent_slug, agent in m.agents.items():
        if agent.team is None:
            continue
        team_agents[agent.team].append(agent_slug)

    coordinator = team_coordinator(m)
    reports_to = (
        f"../../agents/{coordinator}/AGENTS.md" if coordinator else "../../COMPANY.md"
    )

    for slug, team in m.teams.items():
        out_dir = teams_root / slug
        out_dir.mkdir(parents=True, exist_ok=True)
        fm = {
            "slug": slug,
            "name": team.name,
            "description": team.description,
            "reportsTo": reports_to,
            "includes": [
                f"../../agents/{a}/AGENTS.md" for a in sorted(team_agents[slug])
            ],
        }
        body = f"\n# {team.name}\n\n{team.description}\n"
        (out_dir / "TEAM.md").write_text(_frontmatter(fm) + body)


def emit_agents(m: Manifest, agents_root: Path) -> None:
    for slug, agent in m.agents.items():
        out_dir = agents_root / slug
        out_dir.mkdir(parents=True, exist_ok=True)
        if agent.team is None:
            reports_to = "../../COMPANY.md"
            tags = ["legal", "executive"]
        else:
            reports_to = f"../../teams/{agent.team}/TEAM.md"
            tags = ["legal", agent.team]
        sources = [{"mode": "port-original"}]
        fm = {
            "slug": slug,
            "name": agent.name,
            "title": agent.title,
            "reportsTo": reports_to,
            "skills": list(agent.skills),
            "tags": tags,
            "metadata": {"sources": sources},
        }
        body = f"\n# {agent.name}\n\n{agent.description.strip()}\n"
        (out_dir / "AGENTS.md").write_text(_frontmatter(fm) + body)


def verify_port_original_skills(m: Manifest, skills_root: Path) -> None:
    """All skills in this company are port-original. Ensure each SKILL.md exists."""
    missing: list[str] = []
    for slug, skill in m.skills.items():
        if not skill.port_original:
            raise SystemExit(
                f"Skill {slug!r} is not port_original, but this company has no upstream. "
                f"Set `port_original: true` in manifest.yaml or add an `upstream` block."
            )
        if not (skills_root / slug / "SKILL.md").exists():
            missing.append(slug)
    if missing:
        raise SystemExit(
            f"Port-original skills missing SKILL.md: {sorted(missing)}. "
            f"Author the file(s) before running build."
        )


def emit_org_chart_dot(m: Manifest) -> str:
    lines = [
        "digraph org {",
        "  rankdir=TB;",
        '  node [shape=box, style=rounded, fontname="Helvetica"];',
        f'  "{m.slug}" [label="{m.name}", style="rounded,filled", fillcolor="#e8f0fe"];',
    ]
    coordinator = team_coordinator(m)

    top_level = [(s, a) for s, a in m.agents.items() if a.team is None]
    for agent_slug, agent in top_level:
        lines.append(f'  "{agent_slug}" [label="{agent.name}", style="rounded,filled", fillcolor="#dcfce7"];')
        lines.append(f'  "{m.slug}" -> "{agent_slug}";')

    team_parent = coordinator if coordinator else m.slug
    for team_slug, team in m.teams.items():
        lines.append(f'  "{team_slug}" [label="{team.name}", fillcolor="#fef3c7", style="rounded,filled"];')
        lines.append(f'  "{team_parent}" -> "{team_slug}";')

    for agent_slug, agent in m.agents.items():
        if agent.team is None:
            continue
        lines.append(f'  "{agent_slug}" [label="{agent.name}"];')
        lines.append(f'  "{agent.team}" -> "{agent_slug}";')
    lines.append("}")
    return "\n".join(lines) + "\n"


def render_org_chart(dot_text: str, out_png: Path) -> None:
    out_png.parent.mkdir(parents=True, exist_ok=True)
    if not shutil.which("dot"):
        print("  (skipping PNG render — graphviz `dot` not on PATH)")
        return
    subprocess.run(
        ["dot", "-Tpng", "-o", str(out_png)],
        input=dot_text, text=True, check=True,
    )


def main() -> None:
    m = load_manifest(ROOT / "manifest.yaml")
    print(f"Building {m.slug} v{m.version} from manifest…")
    print(f"  {len(m.agents)} agents, {len(m.teams)} teams, {len(m.skills)} port-original skills")

    emit_company(m, ROOT / "COMPANY.md")
    emit_teams(m, ROOT / "teams")
    emit_agents(m, ROOT / "agents")
    verify_port_original_skills(m, ROOT / "skills")

    dot = emit_org_chart_dot(m)
    (ROOT / "images").mkdir(exist_ok=True)
    (ROOT / "images" / "org-chart.dot").write_text(dot)
    render_org_chart(dot, ROOT / "images" / "org-chart.png")

    print("Build complete.")


if __name__ == "__main__":
    main()
