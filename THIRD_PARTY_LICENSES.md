# Third-Party Licenses

`agent-workbench` bundles 73 carefully selected third-party skills under `skills/third-party/`, each distributed under its original permissive license (`MIT` or `Apache-2.0`) alongside its verbatim upstream `LICENSE` / `LICENSE.txt` file. Copyleft (`GPL`/`AGPL`), proprietary binaries, unlicensed files, and non-commercial (`CC-BY-NC`) skills are **never vendored** in this repository and are only referenced as optional external links in `skills/curated_skill_sources.json`.

## Summary of Vendored Packs

| Directory | Upstream Repository | License | Copyright Holder | Skill Count |
|---|---|---|---|---:|
| `skills/third-party/obra-superpowers` | `https://github.com/obra/superpowers` | MIT | Jesse Vincent | 15 |
| `skills/third-party/mattpocock-skills` | `https://github.com/mattpocock/skills` | MIT | Matt Pocock | 14 |
| `skills/third-party/everything-claude-code` | `https://github.com/affaan-m/everything-claude-code` | MIT | Affaan Mustafa | 21 |
| `skills/third-party/context-engineering-skills` | `https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering` | MIT | Context Engineering Agent Skills Contributors | 11 |
| `skills/third-party/tronghieu-agent-skills` | `https://github.com/tronghieu/agent-skills` | MIT | Hieu T. Luu | 4 |
| `skills/third-party/awesome-copilot` | `https://github.com/github/awesome-copilot` | MIT | GitHub, Inc. | 2 |
| `skills/third-party/addyosmani-agent-skills` | `https://github.com/addyosmani/agent-skills` | MIT | Addy Osmani | 2 |
| `skills/third-party/poka-yoke` | `https://github.com/rainmanjam/poka-yoke` | MIT | rainmanjam | 1 |
| `skills/third-party/anthropic-skills` | `https://github.com/anthropics/skills` | Apache-2.0 | Anthropic | 3 |

## Upstream License References & Pinned Updates

- **MIT Packs (`obra-superpowers`, `mattpocock-skills`, `everything-claude-code`, `context-engineering-skills`, `tronghieu-agent-skills`, `awesome-copilot`, `addyosmani-agent-skills`, `poka-yoke`):** Standard MIT License terms apply; verbatim `LICENSE` files are preserved in each upstream directory under `skills/third-party/<pack>/LICENSE`.
- **Newly added MIT packs & skills:**
  - `obra-superpowers` (`22f0b463e7a5e579904dd6211a520321035526f7`): added `diagnosing-superpowers` (15 total).
  - `mattpocock-skills` (`fe3b143d813e0d9f0b22531e4e4c5f239745d643`): added `grill-with-docs`, removed stub alias `grill-me` (14 total).
  - `everything-claude-code` (`4adeee6732a12d1540f49a4d50a38ce8c97f9a53`): added `security-review` (21 total).
  - `tronghieu-agent-skills` (`https://github.com/tronghieu/agent-skills`, pinned `2ff973772abce5763a2ac4a94b178433d3c67ebd`, MIT, `Copyright (c) 2026 Hieu T. Luu`): `critical-thinking`, `deep-reader`, `diataxis-writer`, `problem-solver` (4 total).
  - `addyosmani-agent-skills` (`https://github.com/addyosmani/agent-skills`, pinned `e997ac5b9a74eab332d5e9793bb38a38c8cfdd74`, MIT, `Copyright (c) 2025 Addy Osmani`): `planning-and-task-breakdown`, `security-and-hardening` (2 total).
- **Apache-2.0 Pack (`anthropic-skills`, `6e83444ffacecd38b93d1be8381967de84a427f6`):** Contains unmodified `anthropic-pdf` (from upstream `skills/pdf`), `mcp-builder`, and `skill-creator` (`3` skills); verbatim Apache License 2.0 text is preserved at `skills/third-party/anthropic-skills/LICENSE.txt`. *(Note: `doc-coauthoring` in `anthropics/skills` is omitted because its folder lacks an explicit `LICENSE.txt` and the repository has no root license file.)*

## Optional Non-Vendored External Sources

Entries marked `"vendored": false` in `skills/curated_skill_sources.json` (such as `basicmachines-co/basic-memory` under `AGPL-3.0`, or `garrytan/gstack` under `MIT` which relies on external CLI binaries) are **not included** in this repository. Users who choose to fetch them locally into the git-ignored `skills/local_catalog/` directory do so under each upstream project's own license and runtime requirements.
