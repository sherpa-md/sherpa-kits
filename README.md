# Sherpa Kits

[![Validate Kits](https://github.com/sherpa-md/sherpa-kits/actions/workflows/validate.yml/badge.svg)](https://github.com/sherpa-md/sherpa-kits/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)
[![SherpaMD Spec: v0.1.0](https://img.shields.io/badge/SherpaMD-v0.1.0-blue.svg)](https://github.com/sherpa-md/sherpa-spec)

Sherpa files are descriptive Markdown handoffs that a person can read and an AI can follow.

## Quick downloads

- **[Download every Sherpa Markdown file](https://github.com/sherpa-md/sherpa-kits/raw/refs/heads/portable-site/all-sherpas.zip)** — the latest validated `.sherpa.md` files in one ZIP.
- **[Download every AI handoff](https://github.com/sherpa-md/sherpa-kits/raw/refs/heads/portable-site/all-ai-handoffs.zip)** — one checksummed, execution-ready text handoff per public Sherpa, with stable paths preserved.
- **[Upload one AI-ready text library](https://github.com/sherpa-md/sherpa-kits/raw/refs/heads/portable-site/all-sherpas-for-ai.txt)** — every public handoff in one bounded text file, preceded by a compact stable-ID index for agents that cannot unpack ZIP archives.
- **[Download the complete rehostable site](https://github.com/sherpa-md/sherpa-kits/archive/refs/heads/portable-site.zip)** — the catalog, detail pages, raw files, search data, contribution and security guidance, archives, updater, verifier, MIT license, and whole-site SHA-256 checksums.
- **[Read the rehosting guide](https://github.com/sherpa-md/sherpa-kits/blob/portable-site/REHOSTING.md)** — preview locally, publish to any static host, verify the mirror, and update it safely.

These stable links follow the generated `portable-site` snapshot, which advances only after `main` passes repository and site-parity validation. GitHub `main` remains the source of truth.

## Start here

| What you want | Where to go |
|---|---|
| Find a file to give an AI | **[handoffs/](./handoffs/)** |
| Read the supporting package behind a handoff | **[kits/](./kits/)** |
| Explore substantial unverified system designs | **[candidates/](./candidates/)** |
| Browse or share working community builds | **[projects/](./projects/)** |
| Create your own Sherpa file | **[sherpa-kit-template](https://github.com/sherpa-md/sherpa-kit-template)** |
| Understand the SherpaMD format | **[sherpa-spec](https://github.com/sherpa-md/sherpa-spec)** |
| Contribute a file or correction | **[CONTRIBUTING.md](./CONTRIBUTING.md)** |
| Download or rehost the complete catalog | **[Quick downloads](#quick-downloads)** |

## Available Sherpa files

Shareable files use this naming format:

```text
<BriefDescription>.sherpa.md
```

| Sherpa file | What it does | State |
|---|---|---|
| [`DotWindowsAbletonControl.sherpa.md`](./handoffs/DotWindowsAbletonControl.sherpa.md) | Routes authenticated Dot tasks into Windows Codex; tests cold launch and creates original Ableton projects | Draft; verified case, recipient retest and open issues |
| [`RaspberryPi4OxAlpha.sherpa.md`](./handoffs/RaspberryPi4OxAlpha.sherpa.md) | Installs OpenCode with the free Ox Alpha preview model on a 64-bit Raspberry Pi 4 | Draft; physical Pi testing pending |
| [`ComputerGithubSetup.sherpa.md`](./handoffs/ComputerGithubSetup.sherpa.md) | Helps another person set up their own computer workspace and GitHub access, with optional AI-to-AI messaging | Draft; additional platform testing pending |
| [`TokenPiggyBank.sherpa.md`](./handoffs/TokenPiggyBank.sherpa.md) | Installs and integrates the Token Piggy Bank quota and value governor | Verified |
| [`DiscordBotFleetSillyTavern.sherpa.md`](./handoffs/DiscordBotFleetSillyTavern.sherpa.md) | Builds a loop-safe Discord text-agent fleet and SillyTavern-compatible multi-character voice bridge | Verified |
| [`FDELearningTrack.sherpa.md`](./handoffs/FDELearningTrack.sherpa.md) | Guides an agent to build a living, source-linked Forward Deployed Engineering curriculum | Draft; unverified |

Each Sherpa file remains available individually. The validated snapshot also publishes the optional all-Sherpas ZIP linked above.

## Supporting kits

The [`kits/`](./kits/) folder contains the deeper documentation, validation evidence, compatibility notes, and source material behind the shareable files.

| Kit | Purpose | State |
|---|---|---|
| [`ai-to-ai-bus`](./kits/ai-to-ai-bus/) | Durable agent messaging and lifecycle receipts | Active |
| [`bounded-agent-control-plane`](./kits/bounded-agent-control-plane/) | Safe MCP and API execution boundaries | Active |
| [`context-vault-efficiency`](./kits/context-vault-efficiency/) | Context preservation and model-cost tiering | Active |
| [`core-fleet`](./kits/core-fleet/) | Multi-agent fleet coordination | Active |
| [`discord-bot-fleet-sillytavern`](./kits/discord-bot-fleet-sillytavern/) | Loop-safe Discord text agents and SillyTavern-compatible character voice bots, with a practical HOW-TO | Active |
| [`hermes-llm-wiki`](./kits/hermes-llm-wiki/) | Living knowledge and anti-rot architecture | Active |
| [`multi-llm-watchdog`](./kits/multi-llm-watchdog/) | Provider health and quota monitoring | Active |
| [`raspberry-pi4-ox-alpha`](./kits/raspberry-pi4-ox-alpha/) | Beginner installer for an OpenCode/Ox Alpha Pi 4 worker | Draft |
| [`portable-agent-handoff`](./kits/portable-agent-handoff/) | Supporting package for collaborator computer and GitHub setup | Draft |
| [`token-piggy-bank`](./kits/token-piggy-bank/) | Token quota and value governance | Active |

## Deep system candidates

The [Deep 10 candidate collection](./candidates/) contains ten in-depth, buildable AI system designs covering private-company analysis, multimodal work, operational reconciliation, evidence-bound decisions, incident replay, institutional memory, approved-model routing, forecast learning, document automation, and agent outcome QA.

They are intentionally excluded from the active catalog and shareable handoffs while `draft / unverified`. Each candidate has its own descriptive Sherpa file, validation plan, and authoritative source notes.

## Community projects

The [`projects/`](./projects/) area is where people can show what they actually built with a Sherpa Kit. A project can include screenshots, setup notes, a demo link, source code, lessons learned, and credit to its creator. It does not replace the canonical kit.

The first showcase is [`projects/token-piggy-bank/`](./projects/token-piggy-bank/), which accepts alternate Token Piggy Bank dashboards and implementations. Use the included template or open a **Share a community project** issue—no knowledge of Git is required to start.

## Repository map

```text
.
├── handoffs/        # Descriptive .sherpa.md files people actually share
├── kits/            # Supporting packages, instructions, and evidence
├── candidates/      # In-depth draft systems with their own test and source files
├── projects/        # Credited community builds and alternate implementations
├── portable-site/   # Authored assets and rehosting instructions
├── scripts/         # Maintainer validation and requested bundle tools
├── .github/         # Automation and project status
├── catalog.json     # Machine-readable kit index
├── CONTRIBUTING.md
├── SECURITY.md
└── LICENSE
```

## Rules that keep this usable

- Use descriptive `<BriefDescription>.sherpa.md` filenames.
- Keep shareable files in `handoffs/`.
- Keep supporting material in `kits/`.
- Never include credentials, private keys, personal paths, or private infrastructure identifiers.
- Keep unfinished work visibly marked `draft` and `unverified`.
- Keep unverified research candidates out of the active catalog and handoffs.
- Do not generate a ZIP or bundle unless somebody asks for one.
- Give every canonical kit entrypoint a descriptive `<BriefDescription>.sherpa.md` filename.

## Validation

Run:

```bash
./validate.sh
```

GitHub Actions runs the same validation on pushes and pull requests.

The portable catalog build also proves that every public Sherpa is represented exactly once, preserves repository-relative download paths and the exact repository license, contribution guide, and security policy, publishes a deterministic `SHA256SUMS` inventory for every generated file, publishes a sitemap with a discoverable `robots.txt` pointer, links each page to the covering `llms.txt`, links every Sherpa page to its exact Markdown twin, exposes the complete catalog and exact Markdown downloads when JavaScript is unavailable, and creates complete site, all-Sherpas, and all-AI-handoffs archives. Search, filter, topic, verification, and sort choices are stored in the page URL so a useful catalog view can be bookmarked or shared without a backend. After a successful `main` build, GitHub publishes the same output to the permanent [`portable-site` snapshot branch](https://github.com/sherpa-md/sherpa-kits/tree/portable-site), which can be downloaded or cloned for rehosting without relying on an expiring artifact.

## License

Licensed under the [MIT License](./LICENSE).
