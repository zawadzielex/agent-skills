# Contributing

Thank you for contributing to this repository. Follow these rules when adding or updating skills.

## Skill Structure

Place each skill in its own directory under `skills/`:

```text
skills/<skill-name>/
├── SKILL.md          # Required: instructions + YAML frontmatter
├── references/       # Optional: examples and reference tables
└── scripts/          # Optional: deterministic helper scripts
```

### `SKILL.md` Requirements

1. Name the directory using lowercase `kebab-case` (letters, digits, hyphens).
2. Start `SKILL.md` with YAML frontmatter containing `name` and `description`.
3. Match the `name` field exactly to the directory name.
4. Clearly state what the skill does and when an agent should trigger it in `description`.
5. Never include private data, API keys, or local machine paths.

### Script Requirements (`scripts/`)

1. Prefer Python 3 standard library with zero external dependencies.
2. Scripts invoked in read-only audit mode must not write files to disk.
3. Add a `--self-test` flag with assertions for deterministic calculation scripts.

## Before Opening a Pull Request

1. Update the **Skills Catalog** table in `README.md`.
2. Run local validation:

```bash
python scripts/validate_skills.py
```

3. Verify that all checks exit with code `0`.
