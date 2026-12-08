# Intention Ally skill and setup source

Use the [official agent setup page](https://www.compair.sh/agent-setup.html) or [published setup manifest](https://www.compair.sh/agent-setup.json) to install the complete supported package.

This directory publishes the current skill and the setup/registration helpers. The source-only checkout does not include the separately distributed product adapter, `scripts/intention-ally.pyz`. The verified official package supplies that runtime and its internal manifest.

## Current delivery and the preview

The skill source describes the 0.6.2 integration candidate, including the Memory & context preview. The published manifest identifies what users can install today; some source commands may precede the public runtime’s availability.

For the currently released product, use your agent to review past messages, monitor new recorded messages, or both. See [getting started](../../docs/getting-started.md).

The memory candidate remains separate from current public desktop downloads while delivery checks finish. See [release status](../../docs/release-status.md) for the qualified scope.

## Source layout

- `SKILL.md` describes the agent workflow and consent boundaries.
- `scripts/bootstrap.py` handles a verified official package and resumable setup.
- `scripts/install.py` registers the skill and local MCP launch path while preserving recognized prior versions.
- `scripts/launch.py` verifies the selected immutable adapter before launching it.
- `START.sh`, `START.command`, and the macOS bootstrap helper provide platform entry points for the complete package.

The source files listed in the root [LICENSE](../../LICENSE) use the MIT license. The product runtime, branding, and media have separate rights described in [NOTICE.md](../../NOTICE.md).
