#!/usr/bin/env python3
"""Validate all Agent Skills in the repository.

Checks:
1. Each directory under skills/ has a valid kebab-case name.
2. Each skill contains SKILL.md with YAML frontmatter containing `name` (matching
   the directory name) and a non-empty `description`.
3. Every Python script under skills/*/scripts/ compiles without syntax errors.
4. Any Python script supporting `--self-test` passes its built-in assertions.
"""

from __future__ import annotations

import py_compile
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"
KEBAB_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def parse_frontmatter(text: str) -> dict[str, str] | None:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        return None

    data: dict[str, str] = {}
    current_key: str | None = None
    for line in lines[1:end_idx]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if not line.startswith((" ", "\t")) and ":" in line:
            key, val = line.split(":", 1)
            key = key.strip()
            val = val.strip()
            current_key = key
            if val in (">-", ">", "|-", "|"):
                data[key] = ""
            else:
                data[key] = val.strip("\"'")
        elif current_key is not None:
            piece = line.strip()
            data[current_key] = f"{data[current_key]} {piece}".strip()
    return data


def validate() -> int:
    if not SKILLS_DIR.is_dir():
        print(f"ERROR: Missing skills directory: {SKILLS_DIR}", file=sys.stderr)
        return 1

    skill_dirs = sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir())
    if not skill_dirs:
        print("ERROR: No skills found in skills/.", file=sys.stderr)
        return 1

    errors: list[str] = []

    for skill_dir in skill_dirs:
        folder = skill_dir.name
        if not KEBAB_RE.match(folder):
            errors.append(f"[{folder}] Directory name must be lowercase kebab-case.")

        skill_md = skill_dir / "SKILL.md"
        if not skill_md.is_file():
            errors.append(f"[{folder}] Missing SKILL.md.")
            continue

        content = skill_md.read_text(encoding="utf-8")
        fm = parse_frontmatter(content)
        if fm is None:
            errors.append(f"[{folder}] SKILL.md missing valid YAML frontmatter (--- ... ---).")
        else:
            name = fm.get("name", "")
            desc = fm.get("description", "")
            if name != folder:
                errors.append(
                    f"[{folder}] Frontmatter `name` ('{name}') must match directory name ('{folder}')."
                )
            if len(desc) < 20:
                errors.append(f"[{folder}] Frontmatter `description` is missing or too short.")

        scripts_dir = skill_dir / "scripts"
        if scripts_dir.is_dir():
            for script in sorted(scripts_dir.glob("*.py")):
                try:
                    py_compile.compile(str(script), doraise=True)
                except py_compile.PyCompileError as exc:
                    errors.append(f"[{folder}] Syntax error in {script.name}: {exc}")
                    continue

                src = script.read_text(encoding="utf-8")
                if "--self-test" in src:
                    proc = subprocess.run(
                        [sys.executable, str(script), "--self-test"],
                        capture_output=True,
                        text=True,
                        check=False,
                    )
                    if proc.returncode != 0:
                        errors.append(
                            f"[{folder}] {script.name} --self-test failed (exit {proc.returncode}): "
                            f"{proc.stderr.strip() or proc.stdout.strip()}"
                        )
                    else:
                        print(f"OK [{folder}] {script.name} --self-test: {proc.stdout.strip()}")

        print(f"OK [{folder}] SKILL.md validated.")

    if errors:
        print("\nVALIDATION FAILED:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(f"\nALL CHECKS PASSED ({len(skill_dirs)} skill(s) validated).")
    return 0


if __name__ == "__main__":
    raise SystemExit(validate())
