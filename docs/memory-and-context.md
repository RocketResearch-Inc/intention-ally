# Your agent’s notes, in view

**Memory & context · December 8, 2026.** Available through local setup **0.7.3** and adapter **0.6.2**. Open it from your updated Codex or Claude Code skill/MCP connector. Native Memory buttons are in prepared Mac/Ubuntu desktop updates completing separate delivery checks. The [public download manifest](https://www.compair.sh/agent-setup.json) identifies the delivered versions.

## One workbench, three views

**Files:** inspect saved guidance, search it, preview a supported edit, save, and Undo. Conflict checks preserve a newer external edit. Each source is selected explicitly.

![Actual Files view, with searchable memory notes and protected editing controls](../media/memory-files.jpg)

**Recorded state:** see the selected conversation, stored-file revisions, visible summaries and source coverage. Opening the view starts no model review, budget or watcher.

**Change history:** compare exact additions and deletions across memory files and readable compaction summaries. Generated summaries are marked as derived; original messages retain their observed source role and cutoff.

![Actual tracked changes between two genuine Claude summaries from the controlled six-compaction run](../media/memory-history.jpg)

## What each source supports

| Source | Inspect | Edit here | Context history |
| --- | --- | --- | --- |
| Claude Code Markdown auto-memory | Yes, after selecting its exact native memory folder | Preview, add/update/remove, Undo | File revisions; readable native summaries and observed hooks |
| Claude project/user instructions | Yes | Supported Markdown files with conflict checks | Recorded file revisions |
| Codex generated `memories` / `memories_v2` | Read-only | Use native Codex controls | Stored-file revisions |
| Explicit Codex `AGENTS.md` guidance | Yes | Preview, supported edits and Undo | Recorded file revisions |
| Codex recorded compaction state | Visible source messages and readable summaries when exposed | No | Exact visible diffs; encrypted checkpoints marked opaque |

Stored text is not proof that a model loaded it for a particular turn. A missing phrase does not establish semantic forgetting. Automated judgments about information gained or lost remain research, separate from these exact diffs.

## Keep the history you choose

Select one native session and transcript. Capture a snapshot, or explicitly start local revision tracking. Pause and Stop are separate from paid conversation monitoring. Claude hooks require a separate opt-in; historical catchup is labeled as catchup. Bounded retention requires consent and affects the local observation cache, not native transcripts or original memory files.

Inspection and tracked diffs make no model calls. Generating a native compaction can consume the harness’s own usage. Local data is not automatically uploaded to the hosted service.

## Ask your agent

After the updated local connector is installed and the harness has reloaded its tools:

```text
Open Intention Ally’s Memory & context workbench for this project.
Show which sources are editable and which are read-only.
Do not edit files or start tracking until I choose the scope.
```

The local `intention_ally_memories` tool and the visual workbench share the implementation. Hosted MCP cannot inspect your computer’s files. [Control reference](agent-controls.md).

## About the screenshots

These are captures of the working interface, not design mockups. The context-history example used controlled planning notes and six genuine Claude compactions; it demonstrates tracked source changes, not a production accuracy score. No customer conversation or raw study dataset is included. [Media provenance](media-provenance.md#memory--context-preview).

[Get started](getting-started.md) · [Current release scope](release-status.md)
