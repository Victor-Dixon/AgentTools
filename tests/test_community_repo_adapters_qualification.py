"""Community V0.1: independent behavioral qualification for five read-only repo adapters.

This suite executes installed ToolRegistry adapters against a disposable Git fixture.
It does not invoke governed remote work or modify customer repositories.
"""
from __future__ import annotations

import hashlib
import subprocess
from pathlib import Path

import pytest

from tools_v2.tool_registry import ToolRegistry


NAMES = (
    "repo.identity",
    "repo.status",
    "repo.branches",
    "repo.compare",
    "repo.worktrees",
)


def _git(path: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(path), *args],
        check=True, capture_output=True, text=True, timeout=20,
    ).stdout.strip()


def _baseline(path: Path) -> Path:
    path.mkdir()
    subprocess.run(
        ["git", "init", "-b", "master", str(path)],
        check=True, capture_output=True, text=True, timeout=20,
    )
    _git(path, "config", "user.name", "Community Qualification")
    _git(path, "config", "user.email", "qualification@example.invalid")
    (path / "README.md").write_text("original\n", encoding="utf-8")
    _git(path, "add", "README.md")
    _git(path, "commit", "-m", "base")
    return path


def _fingerprint(repo: Path) -> tuple[str, str, str]:
    refs = _git(repo, "show-ref", "--heads")
    head = _git(repo, "rev-parse", "HEAD")
    index = _git(repo, "ls-files", "-s")
    return refs, head, index


def test_community_readonly_adapters_positive_and_no_ref_mutation(tmp_path: Path) -> None:
    repo = _baseline(tmp_path / "repo")
    _git(repo, "checkout", "-b", "feat/local")
    (repo / "feature.txt").write_text("feature\n", encoding="utf-8")
    _git(repo, "add", "feature.txt")
    _git(repo, "commit", "-m", "feature")
    _git(repo, "checkout", "master")
    (repo / "README.md").write_text("modified\n", encoding="utf-8")
    (repo / "untracked.txt").write_text("untracked\n", encoding="utf-8")

    detached = tmp_path / "detached"
    _git(repo, "worktree", "add", "--detach", str(detached), "HEAD")
    (detached / "scratch.txt").write_text("scratch\n", encoding="utf-8")

    registry = ToolRegistry()
    before = _fingerprint(repo)
    before_files = {
        p.name: hashlib.sha256(p.read_bytes()).hexdigest()
        for p in repo.iterdir() if p.is_file()
    }

    results = {
        name: registry.get_tool(name).execute({
            "path": str(repo), **({"base": "master", "head": "feat/local"} if name == "repo.compare" else {})
        })
        for name in NAMES
    }

    assert all(result.success is True and result.exit_code == 0 for result in results.values())
    assert results["repo.identity"].output["current_branch"] == "master"
    assert results["repo.identity"].output["path"] == str(repo.resolve())
    assert results["repo.status"].output["dirty_count"] == 1
    assert results["repo.status"].output["untracked_count"] == 1
    assert results["repo.branches"].output["local_count"] == 2
    assert results["repo.compare"].output["ahead"] == 1
    assert results["repo.compare"].output["behind"] == 0
    assert results["repo.worktrees"].output["count"] == 2
    assert results["repo.worktrees"].output["detached_count"] == 1
    assert _fingerprint(repo) == before, "inspection changed Git refs/HEAD/index"
    assert {
        p.name: hashlib.sha256(p.read_bytes()).hexdigest()
        for p in repo.iterdir() if p.is_file()
    } == before_files, "inspection changed user file contents"


@pytest.mark.parametrize("name", NAMES)
def test_community_readonly_adapters_fail_closed_outside_git(tmp_path: Path, name: str) -> None:
    plain = tmp_path / "not-a-repository"
    plain.mkdir()
    tool = ToolRegistry().get_tool(name)
    params = {"path": str(plain)}
    if name == "repo.compare":
        params.update(base="master", head="feature")
    result = tool.execute(params)
    assert result.success is False, name
    assert result.exit_code != 0, name
    assert result.output is None, name
    assert result.error_message, name


def test_community_compare_rejects_missing_revision_without_ref_mutation(tmp_path: Path) -> None:
    repo = _baseline(tmp_path / "repo")
    before = _fingerprint(repo)
    result = ToolRegistry().get_tool("repo.compare").execute(
        {"path": str(repo), "base": "master", "head": "does-not-exist"}
    )
    assert result.success is False and result.exit_code != 0 and result.output is None
    assert result.error_message
    assert _fingerprint(repo) == before


@pytest.mark.parametrize("name", NAMES)
def test_community_registry_specs_require_path(name: str) -> None:
    tool = ToolRegistry().get_tool(name)
    ok, missing = tool.validate({})
    assert ok is False and "path" in missing
    assert tool.get_spec().name == name
    assert tool.get_spec().category == "repo"


def test_community_compare_spec_requires_both_refs() -> None:
    tool = ToolRegistry().get_tool("repo.compare")
    ok, missing = tool.validate({"path": "."})
    assert ok is False and set(missing) == {"base", "head"}
