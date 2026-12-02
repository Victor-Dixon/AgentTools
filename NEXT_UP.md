# NEXT UP — AgentTools

**Updated:** 2026-09-20
**Primary SSOT:** `docs/root/MASTER_TASK_LOG.md`
**Strategic inventory:** `MASTER_TASK_LIST.md`
**Canonical domain model:** `docs/architecture/DOMAIN_MODEL.md`

This file is an immediate-action mirror, not a backlog or historical log. Status and evidence belong in the SSOT first.

## Immediate actions

1. **Keep the Discord Architect Connector live-send gate off.** No VPS deploy, Discord live send, or bot-permission expansion. HTTP/OAuth reachability remains `Unknown` until independently evidenced.
2. **Verify reusable marketing/API/MCP promotion candidates.** Compare bridge requirements with AgentTools and `socialmediamanager`; classify each candidate and require provenance, auth/risk review, deduplication, a narrow verification, and a promotion manifest.
3. **Confirm CPC/cliprun helpers still match current phone/desktop lanes.** Identify current owners and consumers before changing helpers; intent and runtime use are `Unknown` until evidenced.
4. **Reconcile uncertain historical claims.** Work through the six `Needs verification` groups in the 2026-08-11 history reconstruction without converting commit subjects into deployment or test success.
5. AT-COMMANDER-INSTALLER-001 | P1 | READY | Repair Commander installer on an isolated branch with mocked system commands.

## Guardrails

- Do not bulk-import API or MCP catalogs.
- Do not store credentials in source, planning artifacts, reports, or prompts.
- Do not infer production operation from a merge, test file, runbook, tag, or deployment-labeled subject.
- Keep SWARM MCP, AgentTools/operator tooling, and Family Focus Board as separate repository lanes.
- Client-supplied `human_approved=true` is not trusted authorization for Discord live send.

## Agent passdown — 2026-09-20 UTC

- **Branch/PR:** replacement PR #29 merged to `master` as `f53c706f`; superseded PR #27 closed; `feat/discord-architect-connector-v0` deleted.
- **Completed:** Reconstruct PR #27 Discord Architect Connector on current master; repair Python 3.10 collection and untrusted client `human_approved`; required `build-and-test` passed on exact head `33776e8b`; merge #29; retire source PR/branch.
- **Evidence:** local `python -m pytest` required set `82 passed, 2 skipped`; GitHub Actions `35520691882` `build-and-test` PASS (`82 passed, 2 skipped`); advisory FAIL on pre-existing legacy tests, not connector collection; `gh pr view 29` state=MERGED; `git push origin --delete feat/discord-architect-connector-v0` succeeded.
- **Blockers:** Live Discord send / HTTP-OAuth / VPS remain unauthorized or `Unknown`. Advisory full suite still fails historically. Open PR #28 (`feat/devlog-poster-mobile-20260919`) is unrelated and was not retired.
- **Next agent ask:** `Do not enable DISCORD_CONNECTOR_ALLOW_LIVE_SEND. Continue the marketing/API/MCP promotion-candidate audit using current contracts, then record evidence in docs/root/MASTER_TASK_LOG.md before updating NEXT_UP.md.`


## Agent passdown — 2026-11-19 UTC

- Branch/PR: docs/control-plane-recovery-deferred-20261119, requested deferred draft.
- Completed: bounded recovery plan and task proposal; implementation NOT STARTED.
- Evidence: connected Control Plane call returned USER_NOT_LOGGED_IN; source entrypoint inspected. Working GitHub Architect queue/VPS path has deletion receipts.
- Blockers: actual deployed transport/auth/service failure remains unverified; recovery deliberately deferred.
- Next agent ask: Resume branch-debt cleanup through existing Architect/VPS path. Take AT-CONTROL-PLANE-RECOVERY-001 later; follow docs/operator/control_plane_recovery_20261119.md without expanding permissions.

## Agent passdown — 2026-11-25 UTC (Agent 1)

- Branch/PR: #38 and #41 merged; exact evidence in SSOT section “2026-11-25 — Agent 1 fleet capability recovery (V2)”.
- Completed: duplicate prevention and runner persistence source integration; 21 and 9 focused tests passed, no new advisory failures. Authenticated existing runner inventory executed with exit 0.
- Evidence: [CI #45710972438](https://github.com/Victor-Dixon/AgentTools/actions/runs/45710972438), [CI #45711742206](https://github.com/Victor-Dixon/AgentTools/actions/runs/45711742206), receipt `e0020116-93a2-4736-9a6e-d64cf4c6bf39`.
- Blockers: live repaired-collector acceptance needs authorized narrow operation; branch retirement needs preservation verification. No protected claim held.
- Next agent ask: consume [existing promotion handoff](https://github.com/Victor-Dixon/DreamVault/issues/228#issuecomment-7175853230); verify runtime without expanding authority; use existing Architect retirement gates. Preserve other active work and dispatcher authority.


## Agent passdown — 2026-11-25 UTC (Agent 4)

- #34/#37 merged; #42 source verified 3/3 at `67dec58e`, CI `45712309029`. See execution SSOT for evidence.
- Completed: #49 merged `34d06306805f287e60aab4022cbd44e8f7ebe56b`; #52 merged `3412cbad4b86abc3e7c1d828e361b775e62aac8c`. Existing adapter CI artifact fixture run `45716832152` returned artifact `15070586520`, 175 bytes, unexpired at original verification. Source/local verification only; authenticated remote workspace activation remains held. Next: gateway owner verifies bounded authenticated workspace contract; preserve Agent1/Agent2 passdowns.


## Agent passdown — 2026-11-25 UTC (Agent 2)

- Local testing/quality recovery integrated through #55; exact evidence in execution SSOT section “2026-11-25 — Agent 2 testing and quality capability recovery”.
- Next: gateway owner consumes existing handoff at https://github.com/Victor-Dixon/DreamVault/issues/228#issuecomment-7177053801; preserve disabled mutation discovery until authorized workspace binding is verified. Actual JS analyzer backend acceptance passed (#57 merged `2b8e2d50`, CI 45719333410: 5/5; required Swarm CI 45719333398 PASS, advisory FAIL). Local Linux fixture only. Remaining gate: authenticated workspace integration owned by gateway lane. No protected lease held.


## Agent passdown — 2026-11-25 UTC (Agent 2 product readiness)

- Branch: `docs/agent2-release-readiness-20261125`. Corrected stale SWARM-003/004 release identity and mechanism against `pyproject.toml`, README and current CI/release runbook; required clean-wheel CI 45720063617 passed, advisory failed. No PyPI account action or upload performed.
- Next: qualify existing SWARM-003/004 and M3 Family Focus Board through Agent4; first demonstrate secure local card/focus workflow with actual tests, not placeholder scripts. Keep remote activation and PyPI release gates intact.

## Agent passdown — 2026-12-02 UTC (Vanguard)

- Branch/PR: `reconcile/383-installer-admission` (#61); engineering target `fix/383-commander-installer` @ `55aada89ec7b0170c9afcabb6f475c05a8c9ec29`.
- Completed: pinned baseline `python3 -m pytest -q tests/test_vps_swarm_commander_deploy.py` — 8 passed, exit 0. [CPC receipt](https://github.com/Victor-Dixon/AgentTools/pull/61#issuecomment-7359312875). See SSOT “2026-12-02 — Vanguard Commander intake verification”.
- Collector/dispatcher: [reported paired admission](https://github.com/Victor-Dixon/DreamVault/issues/228#issuecomment-7223937067) selected exact task; baseline/partial inputs withheld assignment; deployment denied. Original commands/raw outputs unavailable; not independently replayed.
- Blockers: paired DreamVault #384 promotion, peer preflight evidence and authenticated worker pickup pending; installer repair not complete. No lease or deployment authority.
- Next agent ask: reconcile paired exact-head CI and recover/replay existing isolated collector/dispatcher acceptance; verify authenticated pickup, then assigned worker runs scoped installer repair and `python -m pytest -q tests/test_vps_swarm_commander_deploy.py` in a qualified environment. Preserve existing task status and protected activation gates.
