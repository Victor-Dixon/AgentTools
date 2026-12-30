#!/usr/bin/env python3
"""
Test suite for swarm_mcp/servers/tasks.py
Increases coverage from 19% to >80%
"""

import json
import pytest
import sys
from pathlib import Path
from unittest.mock import patch

# Add the project root to the path
sys.path.insert(0, str(Path(__file__).parent.parent))

from swarm_mcp.servers.tasks import (
    read_task_log,
    write_task_log,
    add_to_inbox,
    mark_task_complete,
    get_tasks,
    select_next_task,
    verify_task_completion,
    recover_system,
    main
)


class TestTasksServer:
    """Test cases for tasks server functions."""

    @patch('swarm_mcp.servers.tasks.TASK_LOG_PATH')
    def test_read_task_log_file_exists(self, mock_path):
        """Test reading task log when file exists."""
        mock_path.exists.return_value = True
        mock_path.read_text.return_value = "# Test content"

        result = read_task_log()

        assert result == "# Test content"
        mock_path.exists.assert_called_once()
        mock_path.read_text.assert_called_once_with(encoding="utf-8")

    @patch('swarm_mcp.servers.tasks.TASK_LOG_PATH')
    def test_read_task_log_file_not_exists(self, mock_path):
        """Test reading task log when file doesn't exist."""
        mock_path.exists.return_value = False

        result = read_task_log()

        assert result == ""
        mock_path.exists.assert_called_once()

    @patch('swarm_mcp.servers.tasks.TASK_LOG_PATH')
    def test_write_task_log_success(self, mock_path):
        """Test successful task log writing."""
        mock_path.write_text.return_value = None

        result = write_task_log("test content")

        assert result is True
        mock_path.write_text.assert_called_once_with("test content", encoding="utf-8")

    @patch('swarm_mcp.servers.tasks.TASK_LOG_PATH')
    def test_write_task_log_failure(self, mock_path):
        """Test task log writing failure."""
        mock_path.write_text.side_effect = Exception("Write failed")

        result = write_task_log("test content")

        assert result is False
        mock_path.write_text.assert_called_once_with("test content", encoding="utf-8")

    @pytest.fixture
    def log(self, tmp_path, monkeypatch):
        path = tmp_path / "MASTER_TASK_LOG.md"
        monkeypatch.setattr("swarm_mcp.servers.tasks.TASK_LOG_PATH", path)
        path.write_text(
            "# Work\n## 📥 INBOX\n\n- [ ] minor [v=1]\n- [x] done [v=100]\n"
            "- [ ] urgent [v=9]\n---\n## 🎯 THIS WEEK\n\n"
            "- [ ] fix more\n- [ ] fix (from Agent-1)\n---\n"
        )
        return path

    def test_add_to_inbox_success(self, log):
        result = add_to_inbox("New task", "Agent-1")
        assert result == {"success": True, "task": "New task", "location": "INBOX"}
        assert get_tasks("INBOX")["tasks"][-1] == "- [ ] New task (from Agent-1)"

    def test_add_to_inbox_no_inbox_section(self, log):
        log.write_text("untouched")
        result = add_to_inbox("New task")
        assert not result["success"] and "INBOX section not found" in result["error"]
        assert log.read_text() == "untouched"

    def test_add_to_inbox_write_failure(self, log):
        with patch("swarm_mcp.servers.tasks.write_task_log", return_value=False):
            assert "Failed to write" in add_to_inbox("task")["error"]

    def test_get_tasks_success(self, log):
        sections = get_tasks()["sections"]
        assert set(sections) == {"INBOX", "THIS WEEK"}
        assert len(sections["INBOX"]) == 3

    def test_get_tasks_specific_section(self, log):
        assert get_tasks("THIS WEEK") == {
            "section": "THIS WEEK", "success": True,
            "tasks": ["- [ ] fix more", "- [ ] fix (from Agent-1)"],
        }

    def test_mark_task_complete_success(self, log):
        assert mark_task_complete("fix")["success"]
        assert get_tasks("THIS WEEK")["tasks"] == ["- [ ] fix more", "- [x] fix (from Agent-1)"]
        assert not mark_task_complete("fix")["success"]

    def test_mark_task_complete_task_not_found(self, log):
        before = log.read_text()
        assert "Task not found" in mark_task_complete("missing")["error"]
        assert log.read_text() == before

    def test_select_next_task_success(self, log):
        result = select_next_task()
        assert result["success"] and result["task"] == "urgent [v=9]"
        assert result["roi_score"] == 9

    @pytest.mark.parametrize("fn,args", [
        (select_next_task, ()), (verify_task_completion, ("test", [])),
        (recover_system, ("ImportError",)),
    ])
    def test_no_stage4(self, fn, args):
        with patch("swarm_mcp.servers.tasks.HAS_STAGE_4", False):
            assert fn(*args) == {"success": False, "error": "Stage 4 modules not available"}

    def test_verify_task_completion_success(self, log):
        checks = [{"type": "file_exists", "target": str(log)}]
        assert verify_task_completion("check", checks)["verified"]
        log.unlink()
        assert not verify_task_completion("check", checks)["verified"]

    def test_recover_system_success(self):
        with patch("swarm_mcp.servers.tasks.RecoveryManager.execute_recovery") as execute:
            plan = recover_system("ImportError")
            assert plan["success"] and plan["analysis"]["component"] == "dependencies"
            assert plan["proposed_strategy"]
            execute.assert_not_called()

    def test_score_tasks_success(self):
        from swarm_mcp.core.task_scoring import ScoredTask, TaskScorer
        low = ScoredTask("1", "first", value=1)
        high = ScoredTask("2", "second", value=9)
        assert TaskScorer().score_tasks([low, high]) == [high, low]

    def test_completed_only_is_not_selectable(self, log):
        log.write_text("## 📥 INBOX\n\n- [x] completed\n---")
        assert not select_next_task()["success"]

    def test_main_initialization(self, capsys):
        with patch("sys.stdin", []):
            main()
        greeting = json.loads(capsys.readouterr().out)
        assert greeting["method"] == "initialize"
        assert greeting["result"]["serverInfo"]["name"] == "swarm-tasks"

    @pytest.mark.parametrize("tool,args,key,value", [
        ("add_task_to_inbox", {"task": "publish"}, "task", "publish"),
        ("get_tasks", {"section": "INBOX"}, "section", "INBOX"),
        ("mark_task_complete", {"task_description": "fix"}, "task", "fix"),
        ("select_next_task", {}, "task", "urgent [v=9]"),
        ("unknown", {}, "error", "Unknown tool: unknown"),
    ])
    def test_main_tools_call(self, log, capsys, tool, args, key, value):
        request = {"jsonrpc": "2.0", "id": 7, "method": "tools/call",
                   "params": {"name": tool, "arguments": args}}
        with patch("sys.stdin", [json.dumps(request), "{"]):
            main()
        init, reply, invalid = map(json.loads, capsys.readouterr().out.splitlines())
        assert (tool in init["result"]["capabilities"]["tools"]) == (tool != "unknown")
        assert reply["id"] == 7 and reply["jsonrpc"] == "2.0"
        result = json.loads(reply["result"]["content"][0]["text"])
        assert result[key] == value and result["success"] == (tool != "unknown")
        assert invalid["id"] is None and "error" in invalid
