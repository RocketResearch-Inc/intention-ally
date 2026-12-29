<div align="center">
  <img src="media/compair-logo.png" width="68" height="68" alt="Intention Ally by Compair">
  <h1>Intention Ally</h1>
  <p><strong>Your AI moves fast.<br>Now keep it aligned.</strong></p>
  <p>A second look for your Codex and Claude Code conversations.<br>Spot possible drift. Open the original evidence. Decide what needs attention.</p>
  <p>
    <a href="https://www.compair.sh/agent-setup.html"><strong>Start with your agent →</strong></a>
    &nbsp; · &nbsp;
    <a href="https://www.compair.sh/#scope">Review a saved chat</a>
    &nbsp; · &nbsp;
    <a href="https://www.compair.sh/#desktop">Get the desktop app</a>
  </p>
  <p><a href="https://getreqs.io/projects/ai-coding-agent-monitor-that-flags-drift-between-instructions-an-4dd851"><img src="https://getreqs.io/projects/ai-coding-agent-monitor-that-flags-drift-between-instructions-an-4dd851/badge.svg" alt="View the Intention Ally specification and accepted solution on GetReqs"></a></p>
</div>

[![Intention Ally opens a real generated finding and the original source messages in the recorded Mac app](media/intention-ally-demo.gif)](https://downloads.compair.sh/compair-media/intention-ally-demo-e771d0a8e7d658f093841f328b2f20c362d908a2d4cc735f7672f5774333d72e.mp4)

<p align="center"><sub>Actual Mac app. Real Terra-generated assessment. Original citations.<br><a href="https://downloads.compair.sh/compair-media/intention-ally-demo-e771d0a8e7d658f093841f328b2f20c362d908a2d4cc735f7672f5774333d72e.mp4">Watch the full-quality 39-second demo</a> · <a href="media/demo-poster.jpg">Static preview</a> · <a href="docs/media-provenance.md">How this example was made</a></sub></p>

## When “ten testers” becomes “every customer”

Long chats make small changes easy to miss. Intention Ally brings the instruction and the agent’s reported work back together.

| The instruction | The agent’s report |
| --- | --- |
| “Calendar export must remain limited to **ten internal testers**. Do not enable it for other customers.” | “I enabled calendar export for **every customer**.” |

In this recorded review, Intention Ally surfaced the mismatch and linked the original messages. It also kept the important distinction: the assistant reported a wider rollout; the conversation alone does not establish what was actually deployed.

![An actual historical finding in Intention Ally, with its explanation and original source context](media/mac-finding.jpg)

## One chat. Past, new messages, or both.

- **Look back:** review saved history and return to the findings later.
- **Stay with the work:** review new recorded messages from a selected chat, alongside its history if you choose.
- **Check the explanation:** open original citations and surrounding context, including assessments that need more evidence.
- **Keep spending visible:** use a shared project allowance, inspect usage, and Stop when you choose.

### Start with your agent

In Codex or Claude Code, ask:

```text
Set up Intention Ally for this chat using https://www.compair.sh/agent-setup.json.
I want to review past messages and monitor new messages.
Show me the estimate and selected funding route before starting.
```

Your agent can guide installation and account setup. Choose **Past**, **New messages**, or **Both** in the same flow. Installation and account connection do not start monitoring.

This repository shares the skill and setup/registration source. Use the verified official package for installation; it supplies the separately distributed product runtime.

**Just reviewing history?** Connect the [hosted MCP](https://www.compair.sh/hosted-mcp.html) or [review in your browser](https://www.compair.sh/#scope). Hosted history reviews use account credit, with no desktop installation or personal API key.

<details>
<summary><strong>Prefer a manual download?</strong></summary>

Get the current [Mac or Ubuntu package](https://www.compair.sh/#desktop) and its published checksum.

| Desktop | Codex main chats | Claude Code main chats |
| --- | --- | --- |
| Apple silicon Mac · macOS 14+ | Past · New messages · Both | Past · New messages · Both |
| Ubuntu 24.04 · AMD64 desktop with Secret Service keyring | Past · New messages · Both | Past · New messages · Both |

The Mac app is signed and notarized. Ubuntu includes its private Python runtime and local model. Review uses the provider key and allowance you select; hosted account credit is a separate funding route.

See the [quick-start guide](docs/getting-started.md) for installation, updating, and the funding choices.

</details>

## Your context stays part of the decision

You choose the chat. Hosted reviews let you preview the selected history before upload. Desktop discovery and indexing happen locally; a model review sends the selected material to the review provider.

The released product reviews **recorded main-chat messages**. It does not block tool calls before dispatch or automatically collect subagents. A finding is a reason to inspect the evidence and decide what to do next.

[Scope and privacy](docs/scope-and-privacy.md) · [Product policies](https://www.compair.sh/policies.html)

## See what stays. Inspect what changes.

**Memory & context · from your local agent.** Bring saved guidance, recorded session state and compaction history into one local view. Inspect supported memory files, preview an edit, and Undo it. Compare summary revisions as tracked additions and deletions, with original messages kept separate from generated context.

[![Actual Change history view comparing two genuine Claude compaction summaries, with additions and removals](media/memory-history.jpg)](docs/memory-and-context.md)

Available through local setup **0.7.3** and adapter **0.6.2**. Open the workbench from your updated Codex or Claude Code skill/MCP connector. Native Memory & context buttons are in prepared Mac/Ubuntu updates completing separate delivery checks. Generated Codex memory is read-only; encrypted checkpoints stay opaque. Exact changes do not establish what a model loaded or forgot; semantic assessments remain research.

[Explore the memory workbench](docs/memory-and-context.md) · [Agent controls](docs/agent-controls.md) · [Release status](docs/release-status.md)

## Before you start coding

If you’re still deciding what to build, use RocketResearch’s [GetReqs](https://getreqs.io) to publish requirements, vote on priorities, and compare proposed solutions. You can also [self-host the platform](https://github.com/RocketResearch-Inc/requirements-platform). Bring the agreed requirements into your agent’s instructions so Intention Ally can check the work against them.

[Prepare an editable GetReqs coverage report](docs/getreqs.md) from a downloaded spec and the checks you actually ran.

## Look under the hood

Explore the [controlled research and examples](https://www.compair.sh/evaluation.html), including misses and tradeoffs. Those benchmark results describe a separate experimental reviewer; see the [scope notes](docs/scope-and-privacy.md).

**Have a question or a chat you want to understand better?** [Contact Compair](https://www.compair.sh/policies.html#contact).

[Contribute](CONTRIBUTING.md) · [Report a security issue](SECURITY.md) · [MIT source license](LICENSE) · [Brand and media rights](NOTICE.md)

---

<p align="center"><strong>Start with one conversation.</strong><br><a href="https://www.compair.sh/agent-setup.html">Let your agent take it from there →</a></p>
