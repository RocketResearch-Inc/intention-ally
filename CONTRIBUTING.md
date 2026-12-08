# Contributing

We welcome focused improvements to the skill, setup experience, documentation, and accessibility.

Start with the user-visible problem and a small reproduction. Keep changes narrow, explain what improves, and describe how you tested it. For setup or registration changes, use a disposable local profile and verify that existing user edits remain intact. These changes should not need a real provider key or a paid model call.

Preserve the setup boundary: installation and account connection do not silently start a review, monitor a chat, or approve spending. Keep recognized prior adapter versions available while a running process may still need them.

The product runtime is distributed separately. Use the [official setup package](https://www.compair.sh/agent-setup.html) to run the complete product; the source-only checkout does not include that runtime.

Please submit source changes and sanitized reproductions. Leave private conversations, local state, credentials, downloaded runtimes, and build artifacts out of contributions. Use [private reporting](SECURITY.md) for security issues.

Contributions to the source files listed in [LICENSE](LICENSE) use that MIT license. Product names and media remain subject to [NOTICE.md](NOTICE.md).
