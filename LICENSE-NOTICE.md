# License and third-party notice

Storytold is released under the [MIT License](LICENSE). It covers this
repository's code and documentation, including the generated plugin. Every plugin
manifest declares `"license": "MIT"`.

The Storytold icon in `assets/` is original work under the same license. It contains
no ArtCraft name or mark.

`packaging/schemas/agent-plugins/1.0.0/plugin.schema.json` is the Agent Plugins
1.0.0 manifest schema from
[agentplugins/agent-plugins-spec](https://github.com/agentplugins/agent-plugins-spec)
at tag `v1.0.0`, unchanged, under the Apache License 2.0 in
`packaging/schemas/agent-plugins/LICENSE-Apache-2.0.txt`. It serves the offline
checks of the source repository and is not part of the generated plugin.

Native Craft applications, the optional MCP SDK, assets, fonts and other upstream
projects are not bundled. Their own licenses and distribution terms remain
separate, and upstream licensing is not inferred from this project. The reference
documents under [docs/sources](docs/sources/README.md) are reproduced unchanged
for project context.

Build and verification patterns were informed by the separate Engineer project.
None of its code, workflow library or license was vendored into this repository.
