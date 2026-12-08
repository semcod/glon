# Ticket 015: Expose --version flag in glon CLI (#18)

- **ID**: ticket-015
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-08

## Goal and scope

Expose `-V` / `--version` CLI version introspection on `glon` (`glon/cli.py`) using `glon.__version__` without running update checks, and cover it with unit tests (`tests/test_cli_version.py`) to resolve `PYTHON-DIST-002` (closes #18).

## Acceptance criteria

- [x] AC-01: `glon --version` and `glon -V` print `glon <__version__>` and exit cleanly without invoking `check_for_updates`.
- [x] AC-02: `tests/test_cli_version.py` and the full repository test suite pass; `PYTHON-DIST-002` is cleared and `./project/governance-check.sh` passes.

## Participants

- Human participant: unresolved; no user-* file was created by this script.
- Agent participant: [ai-antigravity.md](ai-antigravity.md)
