# Third-Party Licenses

`agent-workbench` bundles 64 carefully selected third-party skills under `skills/third-party/`, each distributed under its original permissive license (`MIT` or `Apache-2.0`) alongside its verbatim upstream `LICENSE` / `LICENSE.txt` file. Copyleft (`GPL`/`AGPL`) and non-commercial (`CC-BY-NC`) skills are **never vendored** in this repository and are only referenced as optional external links in `skills/curated_skill_sources.json`.

## Summary of Vendored Packs

| Directory | Upstream Repository | License | Copyright Holder | Skill Count |
|---|---|---|---|---:|
| `skills/third-party/obra-superpowers` | `https://github.com/obra/superpowers` | MIT | Jesse Vincent | 14 |
| `skills/third-party/mattpocock-skills` | `https://github.com/mattpocock/skills` | MIT | Matt Pocock | 14 |
| `skills/third-party/everything-claude-code` | `https://github.com/affaan-m/everything-claude-code` | MIT | Affaan Mustafa | 20 |
| `skills/third-party/context-engineering-skills` | `https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering` | MIT | Context Engineering Agent Skills Contributors | 11 |
| `skills/third-party/awesome-copilot` | `https://github.com/github/awesome-copilot` | MIT | GitHub, Inc. | 2 |
| `skills/third-party/poka-yoke` | `https://github.com/rainmanjam/poka-yoke` | MIT | rainmanjam | 1 |
| `skills/third-party/anthropic-skills` | `https://github.com/anthropics/skills` | Apache-2.0 | Anthropic | 2 |

## Upstream License References

- **MIT Packs (`obra-superpowers`, `mattpocock-skills`, `everything-claude-code`, `context-engineering-skills`, `awesome-copilot`, `poka-yoke`):** Standard MIT License terms apply; verbatim `LICENSE` files are preserved in each upstream directory under `skills/third-party/<pack>/LICENSE`.
- **Apache-2.0 Pack (`anthropic-skills`):** Contains unmodified `mcp-builder` and `skill-creator` documentation packs; verbatim Apache License 2.0 text is preserved at `skills/third-party/anthropic-skills/LICENSE.txt`.

## Optional Non-Vendored External Sources

Entries marked `"vendored": false` in `skills/curated_skill_sources.json` (such as `basicmachines-co/basic-memory`, licensed `AGPL-3.0`) are **not included** in this repository. Users who choose to fetch them locally into the git-ignored `skills/local_catalog/` directory do so under the upstream project's own license terms.
