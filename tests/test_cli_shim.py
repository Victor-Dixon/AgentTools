"""Exercise the legacy script itself, separate from the tools.cli package."""

import ast
import importlib
import runpy
from pathlib import Path
from unittest.mock import patch

import pytest

SHIM = Path(__file__).resolve().parents[1] / "tools" / "cli.py"


def test_shim_delegates_without_running_on_import():
    target = importlib.import_module("tools.cli.main")
    assert callable(target.main)
    with patch.object(target, "main") as delegate:
        namespace = runpy.run_path(str(SHIM))
        delegate.assert_not_called()
        assert namespace["main"] is delegate
        assert "Legacy CLI module shim" in namespace["__doc__"]
        assert "tools/cli.py" in namespace["__doc__"]


@pytest.mark.parametrize("status", [0, 1, 42, None])
def test_execution_preserves_exit_code(status):
    target = importlib.import_module("tools.cli.main")
    with patch.object(target, "main", return_value=status) as delegate:
        with pytest.raises(SystemExit) as caught:
            runpy.run_path(str(SHIM), run_name="__main__")
        delegate.assert_called_once_with()
        assert caught.value.code == status


@pytest.mark.parametrize("error", [SystemExit(7), RuntimeError("dispatcher failure"), ImportError("dependency")])
def test_dispatch_failure_propagates(error):
    target = importlib.import_module("tools.cli.main")
    with patch.object(target, "main", side_effect=error) as delegate:
        with pytest.raises(type(error)) as caught:
            runpy.run_path(str(SHIM), run_name="__main__")
        assert caught.value is error
        delegate.assert_called_once_with()


def test_script_structure():
    source = SHIM.read_text(encoding="utf-8")
    assert source.startswith("#!/usr/bin/env python3")
    assert any(isinstance(node, ast.ImportFrom) and node.module == "__future__"
               and any(alias.name == "annotations" for alias in node.names)
               for node in ast.parse(source).body)


def test_shim_uses_public_entrypoint():
    from tools.cli import main
    assert callable(main)
    assert runpy.run_path(str(SHIM))["main"] is importlib.import_module("tools.cli.main").main
