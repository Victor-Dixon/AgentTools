import json
import sys
import urllib.error
from pathlib import Path
from unittest.mock import MagicMock

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "mcp_servers"))
import dreamos_control_plane_server as mcp
from agent_tools import discord_architect_connector as discord
from agent_tools.discord_architect_connector.export_history import collect

THREAD = "1345517573126488084"
KEY = "dream_devlog"


@pytest.fixture
def router(monkeypatch, tmp_path):
    cfg = tmp_path / "router.json"
    cfg.write_text(json.dumps({"routes": {}, "connector_read_only_routes": {
        KEY: {"channel_id": THREAD, "channel_name": "Dream devlog"}}}))
    monkeypatch.setenv("DISCORD_ROUTER_CONFIG", str(cfg))
    monkeypatch.setenv("DISCORD_BOT_TOKEN", "dummy")
    net = MagicMock()
    monkeypatch.setattr(discord, "_fetch_messages", net)
    return net


def msg(i):
    return {"id": str(i), "channel_id": THREAD, "timestamp": "2026-01-01T00:00:00Z",
            "content": "x" * 330, "author": {"username": "hidden"}}


def test_read_not_send(router, monkeypatch):
    monkeypatch.setenv(discord.LIVE_SEND_ENV, "1")
    assert not discord.send_message_allowlisted("no", KEY, dry_run=False)["ok"]
    assert discord.read_messages(KEY)["dry_run"]
    assert KEY in discord.read_channels()["read_only_routes"]
    router.assert_not_called()


def test_facade_paginates(router):
    router.return_value = [msg(9), msg(7)]
    reply = mcp.handle({"id": 1, "method": "tools/call", "params": {
        "name": "read_messages", "arguments": {"route_key": KEY, "before": "10", "live": True}}})
    page = json.loads(reply["result"]["content"][0]["text"])
    assert page["next_before"] == "7"
    assert router.call_args.args[0].full_url.endswith("?limit=10&before=10")
    assert "before" in mcp.TOOL_SCHEMAS["read_messages"]["inputSchema"]["properties"]
    assert "hidden" not in json.dumps(page)


def test_walk_to_empty_and_verify_bounds(router):
    router.side_effect = [[msg(10), msg(9)], [msg(5)], [], [msg(5)], [msg(10)]]
    export = collect()
    assert [x["id"] for x in export["messages"]] == ["5", "9", "10"]
    assert export["messages"][0]["content"] == "x" * 330
    assert export["receipt"]["terminal_empty"] is True
    assert "hidden" not in json.dumps(export)
    assert "&before=5" in router.call_args_list[2].args[0].full_url


@pytest.mark.parametrize("bad", ["-1", "0", "1&after=2", True, "１２", "1"*25])
def test_bad_cursor(router, bad):
    assert not discord.read_messages(KEY, live=True, before=bad)["ok"]
    router.assert_not_called()


@pytest.mark.parametrize("bad", [[], {}, [msg(4), msg(4)], [msg(2), msg(3)],
    [dict(msg(1), channel_id="8")], [dict(msg(1), content="")]])
def test_no_false_success(router, bad):
    router.return_value = bad
    with pytest.raises(RuntimeError):
        collect()


def test_cursor_repeat(router):
    router.return_value = [msg(7)]
    assert not discord.read_messages(KEY, live=True, before="7")["ok"]


def test_http_error(router):
    router.side_effect = urllib.error.HTTPError("url", 403, "failure", {}, None)
    with pytest.raises(RuntimeError, match="403"):
        collect()


def test_missing_credential(router, monkeypatch):
    monkeypatch.delenv("DISCORD_BOT_TOKEN")
    with pytest.raises(RuntimeError, match="BOT_TOKEN_MISSING"):
        collect()
    router.assert_not_called()


def test_rate_limit_retry_and_history_change(router, monkeypatch):
    monkeypatch.setattr("time.sleep", lambda _: None)
    router.side_effect = [urllib.error.HTTPError("url", 429, "slow", {}, None),
                          [msg(9)], [], [msg(9)], [msg(10)]]
    with pytest.raises(RuntimeError, match="HISTORY_CHANGED"):
        collect()


def test_wrong_thread_disabled_even_if_write_listed(router, monkeypatch):
    import os
    cfg = Path(os.environ["DISCORD_ROUTER_CONFIG"])
    cfg.write_text(json.dumps({"connector_allowlist": [KEY],
                                "connector_read_only_routes": {KEY: {"channel_id": "1"}}}))
    assert not discord.read_messages(KEY, live=True)["ok"]
    assert not discord.send_message_allowlisted("no", KEY, dry_run=False)["ok"]
    router.assert_not_called()
