# Start with one conversation

Intention Ally supports selected Codex and Claude Code main chats. You can review their history, monitor new recorded messages, or do both.

## Let your agent handle setup

Open the [agent setup page](https://www.compair.sh/agent-setup.html), or give your local agent this request:

```text
Set up Intention Ally for this chat using https://www.compair.sh/agent-setup.json.
I want to review past messages and monitor new messages.
Show me the estimate and selected funding route before starting.
```

The published manifest supplies the exact package and checksums. Setup can pause for an ordinary macOS permission or account approval. Resume the same command after completing that step. Reload the harness when it needs to discover a newly registered MCP connection.

The source checkout contains the skill and setup/registration helpers. Installation uses the complete official package, which includes the separately distributed product adapter. A source-only checkout does not contain that runtime.

Account setup does not approve a review or start monitoring. Before starting, check the selected chat, review choice, estimate, funding route, and spending limit.

## Review history without installing

Use either route:

- [Hosted MCP](https://www.compair.sh/hosted-mcp.html): connect an OAuth-capable agent client, select the history to review, and approve the estimate.
- [Browser review](https://www.compair.sh/#scope): choose a supported saved chat, preview the selected content, sign in, and review the estimate.

Hosted reviews use account credit. You do not need the desktop app or your own model-provider key. Unused credit remains on the account; there are no automatic top-ups. See the [current funding policy](https://www.compair.sh/policies.html).

## Install the desktop yourself

Get the [current download and checksum](https://www.compair.sh/#desktop).

| Computer | Installation |
| --- | --- |
| Apple silicon Mac, macOS 14 or later | Extract the ZIP and open Intention Ally. Complete the normal first-open confirmation, then choose Install. First setup downloads the pinned prerequisites. |
| Ubuntu 24.04 AMD64 desktop | Extract the ZIP. Run `sh START.sh` as your normal desktop user, then open Intention Ally from Applications. A Secret Service keyring is required. |

Connect the account, choose a Codex or Claude Code main chat, then select **Past**, **New messages**, or **Both**. Desktop provider-key routes use the key and allowance you select. Enter keys only in the app’s protected credential flow.

## Return to the evidence

Open Findings to inspect an assessment, its original citations, and surrounding context. You can return to saved work after stopping. Review the displayed coverage as well as the findings; unreviewed material is not a clean bill of health.

Stop prevents new work from being admitted. Check the final worker and spending status; a request already sent to a provider can take time to settle, and an uncertain response remains visible.

## Update without losing your place

Agent-adapter upgrades retain recognized prior versions and preserve local configuration. They do not silently replace an existing desktop app. Use the desktop’s published update instructions when you need a newer native build.

Stop active work and close the old app before a manual desktop update. Keep the previous installation for its saved work. Ubuntu preserves existing destinations; choose a fresh folder for an updated manual installation. Automatic state or key migration is not implied.

[Memory & context](memory-and-context.md) is available from the updated local skill/MCP connector (setup **0.7.3**, adapter **0.6.2**). Native Memory buttons remain part of a separate pending desktop update. [Update the connector](https://www.compair.sh/agent-setup.html#skill-update), then reload your harness to discover its tools.
