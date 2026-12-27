# Ticket 017: Add canonical wellmanifest_governance.py pytest plugin

- **ID**: ticket-017
- **Owner**: agent:antigravity
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-27

## Goal and scope

SESSION_EXECUTION_AUTHORIZATION: Install the canonical `wellmanifest_governance.py` pytest plugin from `wellmanifest/new-project@d27c2562dc9f0d4caa8c0ce77be9db98658e29ac` (`v0.20.186`) to unblock `semcod/glon#23` (`addopts = "-p wellmanifest_governance"`) and `0.20.186` adoption.

## Acceptance criteria

- [x] AC-01: `wellmanifest_governance.py` matches `template/files/wellmanifest_governance.py` from `d27c2562dc9f0d4caa8c0ce77be9db98658e29ac` (SHA-256 `a5898cf803882f6eb507dfa5de968a630f0d300179348af94ed8658a91638350`).
- [x] AC-02: `./project/governance-check.sh --actor ci` passes.

## Participants

- Human participant: unresolved; no user-* file was created by this script.
- Agent participant: [ai-antigravity.md](ai-antigravity.md)
