"""Community V0.1: source-pinned config adapter qualification.

RED is intentional for a silent-success check-imports failure until an owning
implementation lane repairs it. No production or customer filesystem touched.
"""
from __future__ import annotations

from pathlib import Path

from tools_v2.tool_registry import ToolRegistry


def _fixture(root: Path, *, facade: str = "from .config_ssot import SETTINGS\n") -> Path:
    core = root / "src" / "core"
    core.mkdir(parents=True)
    (core / "config_ssot.py").write_text("SETTINGS = {}\n", encoding="utf-8")
    (core / "unified_config.py").write_text(facade, encoding="utf-8")
    (root / "src" / "consumer.py").write_text(
        "from core.config_ssot import SETTINGS\n", encoding="utf-8"
    )
    return root


def test_config_sources_detail_is_read_only(tmp_path: Path, monkeypatch) -> None:
    project = _fixture(tmp_path / "repo")
    monkeypatch.chdir(project)
    before = {str(p.relative_to(project)): p.read_bytes() for p in project.rglob("*") if p.is_file()}
    result = ToolRegistry().get_tool("config.list-sources").execute({"detail": True})
    assert result.success is True and result.exit_code == 0
    names = {entry["name"] for entry in result.output["sources"]}
    assert {"config_ssot.py", "unified_config.py"} <= names
    assert result.output["count"] >= 2
    assert all("lines" in row and "claims_ssot" in row for row in result.output["sources"])
    after = {str(p.relative_to(project)): p.read_bytes() for p in project.rglob("*") if p.is_file()}
    assert after == before


def test_config_ssot_reports_good_and_bad_facades(tmp_path: Path, monkeypatch) -> None:
    project = _fixture(tmp_path / "repo")
    monkeypatch.chdir(project)
    tool = ToolRegistry().get_tool("config.validate-ssot")
    good = tool.execute({})
    assert good.success and good.output["compliant"] is True
    assert good.output["ssot_exists"] and good.output["facade_delegates"]
    (project / "src/core/unified_config.py").write_text("SETTINGS = {}\n", encoding="utf-8")
    bad = tool.execute({})
    assert bad.success and bad.output["compliant"] is False
    assert bad.output["facade_delegates"] is False
    assert any("does not delegate" in issue for issue in bad.output["issues"])


def test_config_imports_must_find_existing_consumer(tmp_path: Path, monkeypatch) -> None:
    """Fail until invalid python -m grep is removed and real matches are returned."""
    project = _fixture(tmp_path / "repo")
    monkeypatch.chdir(project)
    tool = ToolRegistry().get_tool("config.check-imports")
    assert tool.validate({}) == (False, ["config_file"])
    result = tool.execute({"config_file": "config_ssot"})
    assert result.success and result.exit_code == 0
    assert result.output["count"] == 1
    assert any("consumer.py" in x for x in result.output["importing_files"])


def test_config_imports_must_not_claim_success_when_worker_is_broken(tmp_path: Path, monkeypatch) -> None:
    """A matching import must never be reported as empty success."""
    project = _fixture(tmp_path / "repo")
    monkeypatch.chdir(project)
    result = ToolRegistry().get_tool("config.check-imports").execute({"config_file": "config_ssot"})
    assert not (result.success and result.output["count"] == 0), "silent success hides broken grep subprocess"


def test_config_sources_empty_project_does_not_claim_compliance(tmp_path: Path, monkeypatch) -> None:
    project = tmp_path / "empty"
    project.mkdir()
    monkeypatch.chdir(project)
    ssot = ToolRegistry().get_tool("config.validate-ssot").execute({})
    assert ssot.success and not ssot.output["compliant"]
    sources = ToolRegistry().get_tool("config.list-sources").execute({})
    assert sources.success and sources.output["count"] == 0
