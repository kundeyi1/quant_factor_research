#!/usr/bin/env python3
"""Validate this methodology-only Codex plugin using the Python standard library."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote


ROOT = Path(__file__).resolve().parents[1]
EXPECTED_SKILLS = {
    "quant-factor-research",
    "quant-data-acquisition",
    "quant-data-cleaning",
    "quant-factor-testing",
    "quant-nav-analysis",
}
FORBIDDEN_RUNTIME_PATHS = {
    "core",
    "environment.yml",
    "tests",
    "scripts/install_skills.py",
    "scripts/run_pipeline.py",
    "scripts/validate.py",
    "skills/quant-factor-construction",
    "skills/quant-layer-backtest",
}
TEXT_SUFFIXES = {".md", ".yaml", ".yml", ".json"}


class Validation:
    def __init__(self) -> None:
        self.failures: list[str] = []
        self.checks = 0

    def require(self, condition: bool, message: str) -> None:
        self.checks += 1
        if not condition:
            self.failures.append(message)


def parse_frontmatter(path: Path, validation: Validation) -> dict[str, str]:
    text = path.read_text(encoding="utf-8-sig")
    match = re.match(r"\A---\s*\n(.*?)\n---(?:\s*\n|\Z)", text, flags=re.DOTALL)
    validation.require(match is not None, f"{path}: missing YAML frontmatter")
    if match is None:
        return {}

    values: dict[str, str] = {}
    for line in match.group(1).splitlines():
        if not line.strip():
            continue
        key, separator, raw = line.partition(":")
        validation.require(bool(separator), f"{path}: invalid frontmatter line {line!r}")
        if not separator:
            continue
        key = key.strip()
        raw = raw.strip()
        validation.require(key not in values, f"{path}: duplicate frontmatter key {key!r}")
        if key == "description":
            try:
                value = json.loads(raw)
            except json.JSONDecodeError:
                value = None
            validation.require(isinstance(value, str), f"{path}: description must be a quoted string")
            if isinstance(value, str):
                values[key] = value
        else:
            values[key] = raw

    validation.require(set(values) == {"name", "description"}, f"{path}: frontmatter must contain only name and description")
    validation.require("TODO" not in text and "[TODO" not in text, f"{path}: unresolved placeholder")
    validation.require(len(text.splitlines()) < 500, f"{path}: SKILL.md exceeds 499 lines")
    return values


def parse_agent_metadata(path: Path, skill_name: str, validation: Validation) -> None:
    if not path.is_file():
        validation.require(False, f"{path}: missing agents/openai.yaml")
        return
    text = path.read_text(encoding="utf-8-sig")
    validation.require(text.splitlines()[:1] == ["interface:"], f"{path}: expected an interface block")
    values: dict[str, str] = {}
    for line in text.splitlines()[1:]:
        match = re.fullmatch(r"  ([a-z_]+):\s*(.+)", line)
        validation.require(match is not None, f"{path}: invalid metadata line {line!r}")
        if match is None:
            continue
        key, raw = match.groups()
        try:
            value = json.loads(raw)
        except json.JSONDecodeError:
            value = None
        validation.require(isinstance(value, str), f"{path}: {key} must be a quoted string")
        if isinstance(value, str):
            values[key] = value

    expected = {"display_name", "short_description", "default_prompt"}
    validation.require(set(values) == expected, f"{path}: interface fields must be {sorted(expected)}")
    short = values.get("short_description", "")
    validation.require(25 <= len(short) <= 64, f"{path}: short_description must contain 25-64 characters")
    validation.require(f"${skill_name}" in values.get("default_prompt", ""), f"{path}: default_prompt must mention ${skill_name}")


def validate_manifest(validation: Validation) -> None:
    path = ROOT / ".codex-plugin" / "plugin.json"
    if not path.is_file():
        validation.require(False, f"{path}: missing plugin manifest")
        return
    try:
        manifest = json.loads(path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as exc:
        validation.require(False, f"{path}: invalid JSON: {exc}")
        return

    validation.require(manifest.get("name") == "quant-factor-research", f"{path}: invalid plugin name")
    validation.require(bool(re.fullmatch(r"\d+\.\d+\.\d+", str(manifest.get("version", "")))), f"{path}: version must use strict semver")
    validation.require(isinstance(manifest.get("description"), str) and bool(manifest["description"].strip()), f"{path}: missing description")
    validation.require(isinstance(manifest.get("author"), dict) and bool(manifest["author"].get("name")), f"{path}: missing author.name")
    validation.require(manifest.get("skills") == "./skills/", f"{path}: skills must be ./skills/")
    validation.require(not ({"apps", "mcpServers", "hooks"} & set(manifest)), f"{path}: declares unsupported or absent companion components")

    interface = manifest.get("interface")
    validation.require(isinstance(interface, dict), f"{path}: missing interface object")
    if not isinstance(interface, dict):
        return
    required = {"displayName", "shortDescription", "longDescription", "developerName", "category", "capabilities", "defaultPrompt"}
    validation.require(required.issubset(interface), f"{path}: incomplete interface metadata")
    prompts = interface.get("defaultPrompt")
    validation.require(isinstance(prompts, list) and 1 <= len(prompts) <= 3, f"{path}: defaultPrompt must contain 1-3 prompts")
    if isinstance(prompts, list):
        validation.require(all(isinstance(prompt, str) and 1 <= len(prompt) <= 128 for prompt in prompts), f"{path}: defaultPrompt entries must be strings of at most 128 characters")


def validate_links(validation: Validation) -> None:
    link_pattern = re.compile(r"(?<![A-Za-z0-9_])!?\[[^\]]*\]\(([^)]+)\)")
    for path in sorted(ROOT.rglob("*.md")):
        if ".git" in path.parts:
            continue
        text = path.read_text(encoding="utf-8-sig")
        for raw_target in link_pattern.findall(text):
            target = raw_target.strip().strip("<>")
            if not target or target.startswith(("#", "http://", "https://", "mailto:")):
                continue
            target = unquote(target.split("#", 1)[0])
            resolved = (path.parent / target).resolve()
            try:
                resolved.relative_to(ROOT)
                inside_root = True
            except ValueError:
                inside_root = False
            validation.require(inside_root and resolved.exists(), f"{path}: broken or escaping relative link {raw_target!r}")


def validate_contents(validation: Validation) -> None:
    python_files = {
        path.relative_to(ROOT).as_posix()
        for path in ROOT.rglob("*.py")
        if ".git" not in path.parts
    }
    validation.require(python_files == {"scripts/validate_bundle.py"}, f"unexpected Python runtime files: {sorted(python_files)}")

    dependency_patterns = {
        "absolute user path": re.compile(r"/(?:Users|home)/[^\s)`]+"),
        "Windows data path": re.compile(r"\b[A-Za-z]:[\\/](?:DATA|data|Quant)\b"),
        "external Quant data root": re.compile(r"\bQUANT_DATA_ROOT\b"),
        "Python core import": re.compile(r"(?m)^\s*(?:from|import)\s+core(?:\.|\s|$)"),
    }
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file() or ".git" in path.parts or path == Path(__file__).resolve():
            continue
        if path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        text = path.read_text(encoding="utf-8-sig", errors="replace")
        validation.require("[TODO" not in text, f"{path}: unresolved placeholder")
        for label, pattern in dependency_patterns.items():
            validation.require(pattern.search(text) is None, f"{path}: contains {label}")


def main() -> int:
    validation = Validation()

    validation.require((ROOT / "README.md").is_file(), "missing repository README.md")
    validation.require(not (ROOT / "SKILL.md").exists(), "plugin root must not masquerade as a single Skill")
    for relative in sorted(FORBIDDEN_RUNTIME_PATHS):
        validation.require(not (ROOT / relative).exists(), f"embedded runtime or retired component still exists: {relative}")

    validate_manifest(validation)

    skills_root = ROOT / "skills"
    if not skills_root.is_dir():
        validation.require(False, "missing skills directory")
        skill_dirs: list[Path] = []
    else:
        skill_dirs = sorted(path for path in skills_root.iterdir() if path.is_dir())
    names = {path.name for path in skill_dirs}
    validation.require(names == EXPECTED_SKILLS, f"expected exactly {sorted(EXPECTED_SKILLS)}; found {sorted(names)}")

    for skill_dir in skill_dirs:
        skill_file = skill_dir / "SKILL.md"
        if not skill_file.is_file():
            validation.require(False, f"{skill_dir}: missing SKILL.md")
            continue
        metadata = parse_frontmatter(skill_file, validation)
        name = metadata.get("name", "")
        validation.require(name == skill_dir.name, f"{skill_file}: name must match directory {skill_dir.name}")
        validation.require(bool(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name)), f"{skill_file}: invalid Skill name")
        validation.require(bool(metadata.get("description", "").strip()), f"{skill_file}: empty description")
        parse_agent_metadata(skill_dir / "agents" / "openai.yaml", skill_dir.name, validation)

    validate_links(validation)
    validate_contents(validation)

    if validation.failures:
        print(f"[FAIL] {len(validation.failures)} problem(s) found after {validation.checks} checks:", file=sys.stderr)
        for failure in validation.failures:
            print(f"- {failure}", file=sys.stderr)
        return 1

    print(f"[PASS] methodology bundle is complete: {len(EXPECTED_SKILLS)} skills, {validation.checks} checks")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
