from pathlib import Path

import pytest

from scripts.check import (
    ValidationError,
    check_cross_references,
    check_port_original_skills_have_body,
    parse_frontmatter,
    validate_frontmatter,
)


def test_validate_frontmatter_rejects_missing_required_field():
    bad = {"slug": "x", "title": "X-er", "reportsTo": "../../teams/t/TEAM.md", "skills": ["s"]}
    with pytest.raises(ValidationError, match="name"):
        validate_frontmatter("agent", bad)


def test_validate_frontmatter_accepts_complete_agent():
    good = {
        "slug": "x", "name": "X", "title": "X-er",
        "reportsTo": "../../teams/t/TEAM.md", "skills": ["s"],
    }
    validate_frontmatter("agent", good)


def test_parse_frontmatter_requires_terminating_marker():
    with pytest.raises(ValidationError, match="unterminated"):
        parse_frontmatter("---\nfoo: bar\n")


def test_check_cross_references_rejects_missing_skill(tmp_path):
    (tmp_path / "agents" / "alpha").mkdir(parents=True)
    (tmp_path / "agents" / "alpha" / "AGENTS.md").write_text(
        "---\nslug: alpha\nname: Alpha\ntitle: A\n"
        "reportsTo: ../../teams/t/TEAM.md\nskills: [does-not-exist]\n---\n"
    )
    (tmp_path / "skills").mkdir()
    with pytest.raises(ValidationError, match="does-not-exist"):
        check_cross_references(tmp_path)


def test_check_cross_references_passes_when_all_resolve(tmp_path):
    (tmp_path / "agents" / "alpha").mkdir(parents=True)
    (tmp_path / "agents" / "alpha" / "AGENTS.md").write_text(
        "---\nslug: alpha\nname: Alpha\ntitle: A\n"
        "reportsTo: ../../teams/t/TEAM.md\nskills: [present]\n---\n"
    )
    (tmp_path / "skills" / "present").mkdir(parents=True)
    (tmp_path / "skills" / "present" / "SKILL.md").write_text(
        "---\nslug: present\nname: P\ndescription: x\n"
        "metadata:\n  sources:\n    - mode: port-original\n      author: a\n      added_in: 0.1.0\n---\n"
    )
    check_cross_references(tmp_path)


def test_check_port_original_skills_requires_sources_block(tmp_path):
    (tmp_path / "skills" / "s1").mkdir(parents=True)
    (tmp_path / "skills" / "s1" / "SKILL.md").write_text(
        "---\nslug: s1\nname: S\ndescription: x\n---\n"
    )
    with pytest.raises(ValidationError, match="metadata.sources"):
        check_port_original_skills_have_body(tmp_path)


def test_check_port_original_skills_passes_with_port_original_source(tmp_path):
    (tmp_path / "skills" / "s1").mkdir(parents=True)
    (tmp_path / "skills" / "s1" / "SKILL.md").write_text(
        "---\nslug: s1\nname: S\ndescription: x\n"
        "metadata:\n  sources:\n    - mode: port-original\n      author: a\n      added_in: 0.1.0\n---\n"
    )
    check_port_original_skills_have_body(tmp_path)
