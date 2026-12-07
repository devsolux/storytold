---
trigger: model_decision
description: Route work in a native Craft app (raster, vector, video, RAW, PDF, layout, workbook, document, slides, CAD, audio, motion, interface, material or texture) to the storytold craft Skill.
---

# Storytold craft routing

1. Read `skills/craft/SKILL.md` at this workspace root and follow it. It is the
   only copy of these instructions; resolve its `references/` links against
   `skills/craft/`.
2. Keep every stop and permission request the Skill names. This rule grants no
   tool, approval, file scope or MCP server.
3. `storytold.py setup` registers servers with Claude Code and Codex only. When
   the server a task needs is not connected in Windsurf, name it, point the user
   to `config/portable.mcp.example.json` to register it themselves, and stop.
   Never edit Windsurf settings.
