# Third-Party Licenses

`agent-workbench` is licensed under **GNU AGPL-3.0** (`LICENSE`), enabling lawful vendoring of upstream open-source skill packs carrying verified **MIT**, **Apache-2.0**, **BSD**, **GPL-3.0**, or **AGPL-3.0** licenses. Currently `92` curated third-party skills across `14` verified upstream repositories are bundled under `skills/third-party/`, each alongside its verbatim upstream `LICENSE` / `LICENSE.txt` file. `CC-BY-NC` (non-commercial) skills and repositories completely lacking an explicit `LICENSE` file are **never vendored** and may only be referenced optionally in `skills/curated_skill_sources.json`.

## Summary of Vendored Packs (`92` Skills Across `14` Packs)

| Directory | Upstream Repository | License | Copyright / Holder | Skill Count |
|---|---|---|---|---:|
| `skills/third-party/obra-superpowers` | `https://github.com/obra/superpowers` | MIT | Jesse Vincent | 15 |
| `skills/third-party/mattpocock-skills` | `https://github.com/mattpocock/skills` | MIT | Matt Pocock | 15 |
| `skills/third-party/everything-claude-code` | `https://github.com/affaan-m/everything-claude-code` | MIT | Affaan Mustafa | 21 |
| `skills/third-party/context-engineering-skills` | `https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering` | MIT | Context Engineering Agent Skills Contributors | 11 |
| `skills/third-party/gstack` | `https://github.com/garrytan/gstack` | MIT | Garry Tan / Y Combinator | 5 |
| `skills/third-party/tronghieu-agent-skills` | `https://github.com/tronghieu/agent-skills` | MIT | Hieu T. Luu | 4 |
| `skills/third-party/addyosmani-agent-skills` | `https://github.com/addyosmani/agent-skills` | MIT | Addy Osmani | 4 |
| `skills/third-party/awesome-copilot` | `https://github.com/github/awesome-copilot` | MIT | GitHub, Inc. | 2 |
| `skills/third-party/osipchuk-agent-skills` | `https://github.com/Osipchuk/agent-skills` | MIT | Evgenii Osipchuk | 2 |
| `skills/third-party/poka-yoke` | `https://github.com/rainmanjam/poka-yoke` | MIT | rainmanjam | 1 |
| `skills/third-party/anthropic-skills` | `https://github.com/anthropics/skills` | Apache-2.0 | Anthropic | 3 |
| `skills/third-party/openai-skills` | `https://github.com/openai/skills` | Apache-2.0 | OpenAI | 1 |
| `skills/third-party/basic-memory` | `https://github.com/basicmachines-co/basic-memory` | AGPL-3.0 | Basic Machines, Co. | 7 |
| `skills/third-party/tracecat-skills` | `https://github.com/TracecatHQ/tracecat` | AGPL-3.0 | Tracecat | 1 |

## Upstream License References & Pinned Commits

- **MIT Packs (`obra-superpowers`, `mattpocock-skills`, `everything-claude-code`, `context-engineering-skills`, `gstack`, `tronghieu-agent-skills`, `addyosmani-agent-skills`, `awesome-copilot`, `osipchuk-agent-skills`, `poka-yoke`):** Verbatim upstream `LICENSE` files live at `skills/third-party/<pack>/LICENSE`.
- **Apache-2.0 Packs:**
  - `anthropic-skills` (`6e83444ffacecd38b93d1be8381967de84a427f6`): `anthropic-pdf` (upstream `skills/pdf`), `mcp-builder`, and `skill-creator`; verbatim Apache 2.0 text at `skills/third-party/anthropic-skills/LICENSE.txt`. *(Note: `doc-coauthoring` remains unvendored because its folder lacks `LICENSE.txt` and `anthropics/skills` has no root license file.)*
  - `openai-skills` (`49f948faa9258a0c61caceaf225e179651397431`): `cli-creator` with verbatim Apache 2.0 `LICENSE.txt` at `skills/third-party/openai-skills/LICENSE.txt`.
- **AGPL-3.0 Packs:**
  - `basic-memory` (`9a99b36071f37648be6549c9b812929e97717f09`): `bm-checkpoint`, `bm-decide`, `bm-orient`, `bm-remember`, `bm-setup`, `bm-status`, `bm-writing`; verbatim AGPL-3.0 `LICENSE` at `skills/third-party/basic-memory/LICENSE`.
  - `tracecat-skills` (`8ecdfe316c20137dc2cacc6bccc7eed6375d51db`): `security-audit`; verbatim AGPL-3.0 `LICENSE` at `skills/third-party/tracecat-skills/LICENSE`.
