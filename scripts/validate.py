#!/usr/bin/env python3
"""Validate portable skills, relative links, script permissions, and public-safety rules."""

from __future__ import annotations

import re
import stat
import sys
from pathlib import Path
from urllib.parse import unquote

import yaml

ALLOWED_FRONTMATTER_KEYS = {
    "name",
    "description",
    "license",
    "allowed-tools",
    "metadata",
    "compatibility",
}

NAME_RE = re.compile(r"^[a-z0-9-]+$")
FRONTMATTER_RE = re.compile(r"^---\r?\n(.*?)\r?\n---(?:\r?\n|$)", re.DOTALL)
FENCE_RE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")
INLINE_CODE_RE = re.compile(r"(`+)([^`]|(?<!`)\1(?!`))*?\1")
MD_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")

PUBLIC_SAFETY_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    (
        "local home path",
        re.compile(r"(?<![A-Za-z0-9._-])/(?:home|Users)/[A-Za-z0-9_][A-Za-z0-9._-]*"),
    ),
    (
        "1Password reference",
        re.compile(r"\bop://[^\s`'\")>]+"),
    ),
    (
        "private host domain",
        re.compile(r"\b[A-Za-z0-9-]+\.(?:ts\.net|home\.arpa|internal|lan)\b", re.IGNORECASE),
    ),
    (
        "Tailscale CGNAT address",
        re.compile(r"\b100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7])\.\d{1,3}\.\d{1,3}\b"),
    ),
    (
        "non-skills personal repo slug",
        re.compile(r"\bmauricekleine/(?!skills(?:\b|$))[A-Za-z0-9._-]+"),
    ),
    (
        "private key header",
        re.compile(r"-----BEGIN (?:[A-Z ]+ )?PRIVATE KEY-----"),
    ),
    (
        "GitHub token",
        re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b"),
    ),
]


def strip_code_blocks(text: str) -> str:
    out: list[str] = []
    in_fence = False
    fence_char = ""
    fence_len = 0

    for line in text.splitlines():
        match = FENCE_RE.match(line)
        if match:
            marker = match.group(1)
            if not in_fence:
                in_fence = True
                fence_char = marker[0]
                fence_len = len(marker)
                out.append("")
                continue
            if marker[0] == fence_char and len(marker) >= fence_len and line.strip() == marker:
                in_fence = False
                fence_char = ""
                fence_len = 0
                out.append("")
                continue
        if in_fence:
            out.append("")
        else:
            out.append(INLINE_CODE_RE.sub("", line))
    return "\n".join(out)


def parse_link_target(raw_target: str) -> str:
    target = raw_target.strip()
    if target.startswith("<") and ">" in target:
        target = target[1 : target.index(">")].strip()
    else:
        target = target.split()[0] if target else ""
    target = target.split("#", 1)[0].split("?", 1)[0]
    return unquote(target)


def validate_skill_dir(skill_dir: Path, root: Path, errors: list[str]) -> None:
    rel_dir = skill_dir.relative_to(root)
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        errors.append(f"{rel_dir}: missing SKILL.md")
        return

    content = skill_md.read_text(encoding="utf-8")
    if not content.startswith("---"):
        errors.append(f"{rel_dir}/SKILL.md: missing YAML frontmatter")
        return

    match = FRONTMATTER_RE.match(content)
    if not match:
        errors.append(f"{rel_dir}/SKILL.md: invalid YAML frontmatter delimiter")
        return

    try:
        frontmatter = yaml.safe_load(match.group(1))
    except yaml.YAMLError as exc:
        errors.append(f"{rel_dir}/SKILL.md: invalid YAML frontmatter: {exc}")
        return

    if not isinstance(frontmatter, dict):
        errors.append(f"{rel_dir}/SKILL.md: frontmatter must be a YAML mapping")
        return

    unexpected = sorted(set(frontmatter.keys()) - ALLOWED_FRONTMATTER_KEYS)
    if unexpected:
        errors.append(
            f"{rel_dir}/SKILL.md: unexpected frontmatter key(s): {', '.join(unexpected)}"
        )

    name = frontmatter.get("name")
    if not isinstance(name, str) or not name.strip():
        errors.append(f"{rel_dir}/SKILL.md: frontmatter 'name' must be a non-empty string")
    else:
        name = name.strip()
        if not NAME_RE.match(name) or name.startswith("-") or name.endswith("-") or "--" in name:
            errors.append(f"{rel_dir}/SKILL.md: frontmatter 'name' ({name!r}) must be kebab-case")
        if len(name) > 64:
            errors.append(f"{rel_dir}/SKILL.md: frontmatter 'name' exceeds 64 characters")
        if name != skill_dir.name:
            errors.append(
                f"{rel_dir}/SKILL.md: frontmatter 'name' ({name!r}) does not match directory ({skill_dir.name!r})"
            )

    description = frontmatter.get("description")
    if not isinstance(description, str) or not description.strip():
        errors.append(f"{rel_dir}/SKILL.md: frontmatter 'description' must be a non-empty string")
    else:
        description = description.strip()
        if "<" in description or ">" in description:
            errors.append(f"{rel_dir}/SKILL.md: frontmatter 'description' cannot contain '<' or '>'")
        if len(description) > 1024:
            errors.append(f"{rel_dir}/SKILL.md: frontmatter 'description' exceeds 1024 characters")

    compatibility = frontmatter.get("compatibility")
    if compatibility is not None:
        if not isinstance(compatibility, str):
            errors.append(f"{rel_dir}/SKILL.md: frontmatter 'compatibility' must be a string")
        elif len(compatibility) > 500:
            errors.append(f"{rel_dir}/SKILL.md: frontmatter 'compatibility' exceeds 500 characters")


def validate_markdown_links(md_path: Path, root: Path, errors: list[str]) -> None:
    rel_path = md_path.relative_to(root)
    root_resolved = root.resolve()
    stripped = strip_code_blocks(md_path.read_text(encoding="utf-8"))

    for lineno, line in enumerate(stripped.splitlines(), start=1):
        for match in MD_LINK_RE.finditer(line):
            raw = match.group(1).strip()
            if not raw or raw.startswith(("#", "http://", "https://", "mailto:")):
                continue
            target = parse_link_target(raw)
            if not target:
                continue
            resolved = (md_path.parent / target).resolve()
            try:
                resolved.relative_to(root_resolved)
            except ValueError:
                errors.append(f"{rel_path}:{lineno}: relative link escapes repository: {raw}")
                continue
            if not resolved.exists():
                errors.append(f"{rel_path}:{lineno}: broken relative link: {raw}")


def validate_scripts(skills_root: Path, root: Path, errors: list[str]) -> None:
    for path in sorted(skills_root.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(root)
        if path.name.startswith("executable_"):
            errors.append(f"{rel}: remove chezmoi 'executable_' prefix")
        if "scripts" in path.relative_to(skills_root).parts[1:-1] and path.suffix == ".sh":
            mode = path.stat().st_mode
            if not (mode & (stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)):
                errors.append(f"{rel}: script is missing executable bit")


def validate_public_safety(paths: list[Path], root: Path, errors: list[str]) -> None:
    for path in paths:
        if not path.is_file():
            continue
        rel = path.relative_to(root)
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for lineno, line in enumerate(text.splitlines(), start=1):
            for label, pattern in PUBLIC_SAFETY_PATTERNS:
                for found in pattern.finditer(line):
                    errors.append(f"{rel}:{lineno}: disallowed {label}: {found.group(0)!r}")


def validate_workflows(root: Path, errors: list[str]) -> None:
    workflows_dir = root / ".github" / "workflows"
    if not workflows_dir.is_dir():
        return
    for wf in sorted(workflows_dir.glob("*.y*ml")):
        rel = wf.relative_to(root)
        try:
            data = yaml.safe_load(wf.read_text(encoding="utf-8"))
        except yaml.YAMLError as exc:
            errors.append(f"{rel}: invalid workflow YAML: {exc}")
            continue
        if not isinstance(data, dict):
            errors.append(f"{rel}: workflow must be a YAML mapping")
            continue
        jobs = data.get("jobs", {})
        if not isinstance(jobs, dict):
            continue
        for job_name, job in jobs.items():
            if not isinstance(job, dict):
                continue
            runs_on = job.get("runs-on")
            labels = [runs_on] if isinstance(runs_on, str) else runs_on if isinstance(runs_on, list) else []
            if any(isinstance(lbl, str) and "self-hosted" in lbl.lower() for lbl in labels):
                errors.append(
                    f"{rel}: job {job_name!r} uses a self-hosted runner on a public repository"
                )


def validate_repo(root: Path) -> list[str]:
    errors: list[str] = []
    skills_root = root / "skills"
    if not skills_root.is_dir():
        return ["missing skills/ directory"]

    skill_dirs: list[Path] = []
    for entry in sorted(skills_root.iterdir()):
        if entry.name.startswith("."):
            continue
        if entry.is_dir():
            skill_dirs.append(entry)
        else:
            errors.append(f"{entry.relative_to(root)}: unexpected file directly under skills/")

    if not skill_dirs:
        errors.append("no skill directories found under skills/")

    for skill_dir in skill_dirs:
        validate_skill_dir(skill_dir, root, errors)

    md_files = sorted(skills_root.rglob("*.md"))
    readme = root / "README.md"
    if readme.is_file():
        md_files.append(readme)
    for md_file in md_files:
        validate_markdown_links(md_file, root, errors)

    validate_scripts(skills_root, root, errors)

    safety_files = [p for p in sorted(skills_root.rglob("*")) if p.is_file()]
    if readme.is_file():
        safety_files.append(readme)
    validate_public_safety(safety_files, root, errors)

    validate_workflows(root, errors)
    return errors


def main(argv: list[str]) -> int:
    if len(argv) > 2:
        print("usage: validate.py [repo-root]", file=sys.stderr)
        return 2
    root = Path(argv[1]).resolve() if len(argv) == 2 else Path(__file__).resolve().parent.parent
    errors = validate_repo(root)
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1
    skill_count = sum(1 for p in (root / "skills").iterdir() if p.is_dir() and not p.name.startswith("."))
    print(f"Validated {skill_count} skills cleanly.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
