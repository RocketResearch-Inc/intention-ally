# Control Intention Ally with your agent

The local skill and MCP adapter use the same controller, saved findings and project allowance as the desktop app. Hosted MCP is the install-free history route using account credit; it does not provide local disk access or ongoing desktop monitoring.

## Local controller controls

| Task | MCP tool |
| --- | --- |
| Detect installation, resume setup and check account connection | `intention_ally_setup` |
| Choose Codex or Claude Code source metadata | `intention_ally_sources` |
| Prepare Past, New messages or Both | `intention_ally_prepare` |
| Configure or explicitly increase the shared cumulative allowance | `intention_ally_budget` |
| List/select attributed saved credentials | `intention_ally_keys` |
| Start authorized work | `intention_ally_start` |
| Recover an accepted/pending operation | `intention_ally_operation` |
| Read actual coverage, worker state and settled/held costs | `intention_ally_status` |
| Open findings and original citations | `intention_ally_findings` |
| Find/reopen saved work | `intention_ally_chats`, `intention_ally_open` |
| Stop and confirm exit/settlement | `intention_ally_stop`, then `intention_ally_status` |
| Return a confirmed idle controller to the native app | `intention_ally_release` |
| Reconcile a complete recorded authentication rejection | `intention_ally_reconcile_auth` |

Keys are entered through the app’s protected credential flow. Raw keys are never MCP arguments. Payments and account approvals retain their browser/OS flows. The adapter does not bypass them or start spending during installation.

## Local Memory & context

Adapter 0.6.2 adds `intention_ally_memories`, with 22 actions:

- Files: `connect`, `list`, `read`, `preview`, `apply`, `undo`, `history`, `open`.
- Selected session: `observer_sessions`, `observer_select`, `observer_capture`, `observer_state`, `observer_timeline`, `observer_revision`, `observer_diff`, `observer_files`.
- Tracking: `observer_start`, `observer_pause`, `observer_stop`, `observer_lifecycle`, `observer_recover`, `observer_retention`.

Select a project/profile and exact native session with consent. Generated Codex stores remain read-only. Edit previews use a file hash; conflicts require refreshing rather than overwriting new work. Observer controls affect local context capture, not the paid review controller.

These controls are available through local setup **0.7.3** and adapter **0.6.2**. Native Memory buttons remain a separate pending desktop update; see the [release scope](release-status.md). Upgrades preserve running old adapters; reload the harness to discover newly registered tools.

## Boundaries

Recorded-message review does not intercept or block tool calls. The hosted connector does not install a collector or read local memory remotely. A finding is evidence to inspect, not a permission ruling. Unknown charges and uncertain sends are preserved; Stop is verified through exit and settlement rather than assumed from a button click.

[Agent setup](https://www.compair.sh/agent-setup.html) · [Memory & context](memory-and-context.md) · [Scope and privacy](scope-and-privacy.md)
