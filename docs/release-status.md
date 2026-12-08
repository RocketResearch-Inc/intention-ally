# Release scope

Snapshot: December 8, 2026. The [published setup manifest](https://www.compair.sh/agent-setup.json) and [download page](https://www.compair.sh/#desktop) identify the current public artifacts.

| Capability | Public offer |
| --- | --- |
| Saved-history review in the browser | Available through the web app, using account credit. |
| Hosted MCP history review | Available to compatible OAuth-capable clients, using account credit. |
| Codex and Claude Code main-chat review on Mac and Ubuntu | Current desktop offer supports Past, New messages, and Both. See the download page for exact platform requirements and checksums. |
| Memory & context workbench and native entry points | Preview candidate, separate from the current public desktop artifacts. Public delivery checks are still being completed. |
| Pre-dispatch tool-call monitoring | Future milestone; not the scope of the released conversation-review product. |

## What the memory candidate has demonstrated

The adapter 0.6.2 candidate and setup package 0.7.2 preserve original native Codex messages separately from derived compaction and retained-context copies. A genuine original message is retained even when its text matches a summary. Metadata records the source cutoff and does not infer human authorship, fresh authorization, or model uptake.

On a controlled Ubuntu 24.04 installation, engineering checks exercised the shipped native Memory callback and installed private Python, selected-session capture, pause, explicit source recovery, Stop, two stable observations after new post-Stop records, and Close/reopen. Saved history and selection persisted, and old local capabilities stopped working after Close. Native Claude Code 2.1.311 hooks were also exercised with scripted local responses.

Those checks used synthetic data and zero external model calls. They are engineering qualification, not an unaided user walkthrough or a new claim about model judgment. The Mac candidate is signed, notarized and verified after a real browser download. Its fresh native setup/account check and immutable-public-download promotion must finish before the preview is described as part of both public desktop downloads.

## What remains bounded

- Native Claude hook delivery was qualified for new or resumed CLI processes. Long-lived TUI settings reload and reboot/autostart are not implied.
- Encrypted compaction summaries remain a visibility limit.
- Original recorded roles do not prove human authorship or authorization.
- Exact revisions do not prove what a model retained or used.
- Hosted account isolation and provider retention are separate concerns from the local memory view.

Existing recorded-message review remains the public product while this preview completes delivery.

## Delivery checkpoint

The owner’s Codex and Claude Code skill installations have been upgraded to the qualified immutable adapter. Fresh local MCP connections expose 15 tools, including the 22 memory actions. This does not change the current public setup manifest or hot-reload an already running harness connection. The prior adapters and ongoing controller work were retained.

Google accepted the public sitemap. Its validation of three repaired canonical URLs is still in progress as of December 8; search ranking and field performance are not guaranteed by static SEO checks.

[See the preview](memory-and-context.md) · [Agent control inventory](agent-controls.md)
