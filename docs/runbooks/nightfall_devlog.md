## Dream devlog history

Use the read-only route `dream_devlog` for thread `1345517573126488084`. The DreamVault router must set that exact string ID in `connector_read_only_routes.dream_devlog.channel_id`. It is intentionally outside the normal send routes. The existing authorized bot needs access to the thread, message history, and message content. Keep its token in the server environment.

On the authenticated host, set DREAMVAULT_ROOT to the reviewed checkout or set DISCORD_ROUTER_CONFIG to the installed router JSON. From AgentTools, choose a new private output path outside the repository.

```bash
umask 077
PYTHONPATH=src python -m agent_tools.discord_architect_connector.export_history "$HOME/nightfall-devlog.json"
```

The exporter walks newest to oldest with an exclusive before cursor, requires an empty terminal page and rechecks both bounds. It rejects empty or unreadable initial history. A changed boundary requires a fresh export. Attachment bytes, authors and external URLs from embed metadata are excluded. Message text can still contain private content. Never commit the export. The receipt covers accessible messages during this read and cannot prove that deleted or inaccessible messages never existed.

For MCP, call read_messages with route_key dream_devlog and live false first. For an authorized live read set live true and use each next_before string as the following before argument. Stop at the empty page. Never infer completeness from a short page. Use the local exporter for the private Nightfall JSON file. Import from History → Archive and clear the device copy when done.
