from pathlib import Path

import pytest
import yaml

from scripts.build import (
    Agent,
    Skill,
    emit_agents,
    emit_company,
    emit_org_chart_dot,
    emit_teams,
    load_manifest,
    team_coordinator,
    verify_port_original_skills,
)

FIXTURE = Path(__file__).parent / "fixtures" / "manifest_minimal.yaml"


def test_load_manifest_returns_structured_object():
    m = load_manifest(FIXTURE)
    assert m.slug == "test-co"
    assert m.upstream is None
    assert m.affiliation == "Test"
    assert "alpha" in m.agents
    assert m.agents["alpha"].team == "team-a"
    assert m.skills["skill-1"].port_original is True


def test_emit_company_produces_valid_yaml_frontmatter_no_upstream(tmp_path):
    m = load_manifest(FIXTURE)
    out_path = tmp_path / "COMPANY.md"
    emit_company(m, out_path)
    text = out_path.read_text()
    assert text.startswith("---\n")
    fm_end = text.find("\n---\n", 4)
    fm = yaml.safe_load(text[4:fm_end])
    assert fm["slug"] == "test-co"
    assert fm["license"] == "Apache-2.0"
    assert "upstream" not in fm.get("metadata", {})  # no upstream block when absent
    assert fm["metadata"]["affiliation"] == "Test"
    body = text[fm_end + len("\n---\n"):]
    assert "## Boundaries" in body
    assert "Test Co" in body


def test_emit_company_includes_upstream_when_present(tmp_path):
    m = load_manifest(FIXTURE)
    # Inject an upstream block
    from scripts.build import Upstream
    m.upstream = Upstream(repo="x/y", commit="abc", license="Apache-2.0")
    out_path = tmp_path / "COMPANY.md"
    emit_company(m, out_path)
    text = out_path.read_text()
    fm_end = text.find("\n---\n", 4)
    fm = yaml.safe_load(text[4:fm_end])
    assert fm["metadata"]["upstream"]["commit"] == "abc"


def test_emit_teams_creates_one_file_per_team(tmp_path):
    m = load_manifest(FIXTURE)
    emit_teams(m, tmp_path)
    team_path = tmp_path / "team-a" / "TEAM.md"
    assert team_path.exists()
    text = team_path.read_text()
    fm_end = text.find("\n---\n", 4)
    fm = yaml.safe_load(text[4:fm_end])
    assert fm["slug"] == "team-a"
    assert fm["includes"] == ["../../agents/alpha/AGENTS.md"]


def test_emit_agents_creates_one_file_per_agent_with_skill_list(tmp_path):
    m = load_manifest(FIXTURE)
    emit_agents(m, tmp_path)
    agent_path = tmp_path / "alpha" / "AGENTS.md"
    text = agent_path.read_text()
    fm_end = text.find("\n---\n", 4)
    fm = yaml.safe_load(text[4:fm_end])
    assert fm["slug"] == "alpha"
    assert fm["reportsTo"] == "../../teams/team-a/TEAM.md"
    assert fm["skills"] == ["skill-1"]
    assert fm["metadata"]["sources"][0]["mode"] == "port-original"


def test_top_level_agent_reports_to_company(tmp_path):
    m = load_manifest(FIXTURE)
    m.agents["chief"] = Agent(
        name="Chief", title="Chief Coordinator",
        description="Top-level coordinator.", skills=["skill-1"], team=None,
    )
    emit_agents(m, tmp_path)
    chief_md = (tmp_path / "chief" / "AGENTS.md").read_text()
    fm_end = chief_md.find("\n---\n", 4)
    fm = yaml.safe_load(chief_md[4:fm_end])
    assert fm["reportsTo"] == "../../COMPANY.md"
    assert "executive" in fm["tags"]


def test_single_top_level_agent_coordinates_teams_in_org_chart():
    m = load_manifest(FIXTURE)
    m.agents["ceo"] = Agent(
        name="CEO", title="CEO",
        description="Coordinates.", skills=["skill-1"], team=None,
    )
    dot = emit_org_chart_dot(m)
    assert f'"{m.slug}" -> "ceo"' in dot
    assert '"ceo" -> "team-a"' in dot
    assert f'"{m.slug}" -> "team-a"' not in dot
    assert '"team-a" -> "alpha"' in dot


def test_team_reports_to_company_when_no_coordinator(tmp_path):
    m = load_manifest(FIXTURE)
    emit_teams(m, tmp_path)
    fm_text = (tmp_path / "team-a" / "TEAM.md").read_text()
    fm_end = fm_text.find("\n---\n", 4)
    fm = yaml.safe_load(fm_text[4:fm_end])
    assert fm["reportsTo"] == "../../COMPANY.md"


def test_team_coordinator_picks_single_top_level_agent():
    m = load_manifest(FIXTURE)
    assert team_coordinator(m) is None  # no top-level agents in fixture
    m.agents["chief"] = Agent(
        name="Chief", title="C", description="d", skills=["skill-1"], team=None,
    )
    assert team_coordinator(m) == "chief"
    m.agents["other"] = Agent(
        name="Other", title="O", description="d", skills=["skill-1"], team=None,
    )
    assert team_coordinator(m) is None  # ambiguous → fallback


def test_verify_port_original_skills_passes_when_files_present(tmp_path):
    m = load_manifest(FIXTURE)
    skills_root = tmp_path / "skills"
    (skills_root / "skill-1").mkdir(parents=True)
    (skills_root / "skill-1" / "SKILL.md").write_text("---\nslug: skill-1\n---\n# body\n")
    verify_port_original_skills(m, skills_root)


def test_verify_port_original_skills_raises_when_file_missing(tmp_path):
    m = load_manifest(FIXTURE)
    skills_root = tmp_path / "skills"
    skills_root.mkdir()
    with pytest.raises(SystemExit, match="(?i)port-original"):
        verify_port_original_skills(m, skills_root)


def test_verify_port_original_skills_raises_when_skill_not_port_original(tmp_path):
    m = load_manifest(FIXTURE)
    m.skills["skill-1"] = Skill(name="Skill One", description="x", port_original=False)
    skills_root = tmp_path / "skills"
    (skills_root / "skill-1").mkdir(parents=True)
    (skills_root / "skill-1" / "SKILL.md").write_text("---\nslug: skill-1\n---\n")
    with pytest.raises(SystemExit, match="(?i)no upstream"):
        verify_port_original_skills(m, skills_root)
