# Agent Skills

An open-source collection of AI agent skills compatible with the [Agent Skills](https://agentskills.io) standard (Antigravity, Claude Code, Cursor, Codex, OpenCode).

## Skills Catalog

| Skill | Version | Description | Assets |
| :--- | :---: | :--- | :--- |
| [`independent-auditor`](skills/independent-auditor/SKILL.md) | 2.0 | Unbiased 0–100 weighted auditor for any artifact (code, strategy, copy, UX, finance, docs) with web fact-checking, strict context isolation, and anti-loop guards (`RE-AUDIT LOCK`, 3-round cap). | `SKILL.md`, `references/examples.md`, `references/usage-patterns.md`, `scripts/score_audit.py` |

## Installation

### Option 1: CLI (`npx skills`)

```bash
npx skills add zawadzielex/agent-skills
```

To install a specific skill only:

```bash
npx skills add zawadzielex/agent-skills --skill independent-auditor
```

### Option 2: Manual Copy

Copy the desired folder from `skills/` into your agent's skills directory:

| Tool | Global Path | Project Path |
| :--- | :--- | :--- |
| **Antigravity** | `~/.gemini/config/skills/` | `.agents/skills/` |
| **Claude Code** | `~/.claude/skills/` | `.claude/skills/` |
| **Cursor** | `~/.cursor/skills/` | `.cursor/skills/` |
| **Codex** | `~/.codex/skills/` | `.agents/skills/` |

Example (PowerShell — Antigravity):

```powershell
Copy-Item -Path ".\skills\independent-auditor" -Destination "$HOME\.gemini\config\skills\independent-auditor" -Recurse -Force
```

## Quick Start: `independent-auditor`

Once installed, invoke the auditor in your agent session:

```markdown
Invoke Independent Auditor (clean context, zero prior preferences, zero task documentation).
- Artifact to audit: src/api/checkout.ts
- Task goal: Safely create a Stripe checkout session with server-side amount validation.
- USER WEIGHTS (optional): AUTO
- HARD REQUIREMENTS (optional): Amount must be calculated strictly from the product database.
- REFERENCE DOCUMENTS (optional): None
```

See the full protocol, golden reports, and real-world usage patterns in:
* [skills/independent-auditor/SKILL.md](skills/independent-auditor/SKILL.md)
* [skills/independent-auditor/references/examples.md](skills/independent-auditor/references/examples.md)
* [skills/independent-auditor/references/usage-patterns.md](skills/independent-auditor/references/usage-patterns.md)

## Local Validation

Run the repository validator to check skill metadata, Python syntax, and built-in self-tests:

```bash
python scripts/validate_skills.py
```

You can also run the deterministic scorer self-test directly:

```bash
python skills/independent-auditor/scripts/score_audit.py --self-test
```

## Repository Layout

```text
agent-skills/
├── .github/workflows/validate.yml   # GitHub Actions CI validation
├── scripts/validate_skills.py       # Frontmatter & Python script validator
├── skills/
│   └── independent-auditor/
│       ├── SKILL.md
│       ├── references/
│       │   ├── examples.md
│       │   └── usage-patterns.md
│       └── scripts/score_audit.py
├── CONTRIBUTING.md
├── LICENSE
└── README.md
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines on adding or updating skills.

## License

Released under the [MIT License](LICENSE).
