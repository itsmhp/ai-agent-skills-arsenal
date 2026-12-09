#!/usr/bin/env python3
"""
AI Agent Skills Arsenal — Cross-Platform Universal Installer
Repository: https://github.com/itsmhp/ai-agent-skills-arsenal.git

Installs and syncs all skills from `.agents/skills/` across:
  - Universal Agents (~/.agents/skills) -> Cursor, Windsurf, Copilot, OpenCode, Cline, Roo
  - Google Antigravity (~/.gemini/config/plugins/html-presentation-studio)
  - Claude Code & Claude Desktop (~/.claude/skills)
  - ChatGPT / OpenAI Codex (~/.codex/skills)
  - Kiro IDE (~/.kiro/skills) & KiroCrew (~/.kiro/crew/skills, if installed)
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path


PLUGIN_DIR_NAME = "html-presentation-studio"
PLUGIN_METADATA = {
    "name": PLUGIN_DIR_NAME,
    "displayName": "AI Agent Skills Arsenal (HTML Presentation & UI Studio)",
    "version": "1.0.0",
    "description": (
        "Cross-AI skills arsenal for interactive 1440x810 HTML presentations, "
        "live simulators, UI/UX design systems, and animated SVG diagrams."
    ),
}


def parse_frontmatter(skill_md: Path) -> tuple[str, str]:
    text = skill_md.read_text(encoding="utf-8", errors="replace")
    match = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n", text, re.S)
    if not match:
        return ("", "")
    fm = match.group(1)
    name_m = re.search(r"^name:\s*(.+)$", fm, re.M)
    desc_m = re.search(r"^description:\s*(.+)$", fm, re.M)
    name = name_m.group(1).strip().strip("\"'") if name_m else ""
    desc = desc_m.group(1).strip().strip("\"'") if desc_m else ""
    if desc in (">-", ">", "|", "|-"):
        lines = []
        after = fm[desc_m.end() :].splitlines()
        for line in after:
            if line.startswith("  ") or line.startswith("\t"):
                lines.append(line.strip())
            elif line.strip() == "":
                continue
            else:
                break
        desc = " ".join(lines)
    return (name, desc)


def remove_existing_path(target: Path) -> None:
    if not os.path.lexists(target):
        return
    if os.name == "nt" and target.is_dir():
        # Safely remove Windows directory junctions first without deleting target contents
        subprocess.run(
            ["cmd", "/c", "rmdir", str(target)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
        )
    if os.path.lexists(target):
        if target.is_symlink() or target.is_file():
            target.unlink()
        else:
            shutil.rmtree(target)


def copy_skill(src: Path, dst: Path, dry_run: bool = False) -> None:
    if dry_run:
        return
    remove_existing_path(dst)
    shutil.copytree(src, dst)


def discover_repo_skills(repo_root: Path) -> list[Path]:
    skills_root = repo_root / ".agents" / "skills"
    if not skills_root.is_dir():
        print(f"[ERROR] Skills source folder not found: {skills_root}", file=sys.stderr)
        sys.exit(1)
    skills = []
    for item in sorted(skills_root.iterdir()):
        if item.is_dir() and (item / "SKILL.md").is_file():
            skills.append(item)
    return skills


def discover_repo_agents(repo_root: Path) -> tuple[list[Path], list[Path]]:
    universal_agents_dir = repo_root / ".agents" / "agents"
    kiro_agents_dir = repo_root / ".kiro" / "agents"
    universal_agents = (
        sorted(f for f in universal_agents_dir.iterdir() if f.is_file())
        if universal_agents_dir.is_dir()
        else []
    )
    kiro_agents = (
        sorted(f for f in kiro_agents_dir.iterdir() if f.is_file())
        if kiro_agents_dir.is_dir()
        else []
    )
    return universal_agents, kiro_agents


def sync_agent_files(
    label: str,
    files: list[Path],
    target_dir: Path,
    skip_existing: bool = False,
    dry_run: bool = False,
) -> None:
    if not files:
        return
    if not dry_run:
        target_dir.mkdir(parents=True, exist_ok=True)
    installed = 0
    skipped = 0
    for src in files:
        dst = target_dir / src.name
        if dst.exists() and skip_existing:
            skipped += 1
            continue
        if not dry_run:
            shutil.copy2(src, dst)
        installed += 1
    prefix = "[DRY-RUN] " if dry_run else "[OK] "
    extra = f" ({skipped} existing preserved)" if skipped else ""
    print(f"  {prefix}{label}: {installed} agent(s) synced{extra}")


def install_global(
    repo_root: Path,
    skills: list[Path],
    skip_existing: bool = False,
    force_crew: bool = False,
    dry_run: bool = False,
) -> None:
    home = Path.home()

    targets: list[tuple[str, Path, bool]] = [
        ("Universal (~/.agents/skills)", home / ".agents" / "skills", False),
        ("Claude (~/.claude/skills)", home / ".claude" / "skills", False),
        ("ChatGPT / Codex (~/.codex/skills)", home / ".codex" / "skills", False),
        ("Kiro IDE (~/.kiro/skills)", home / ".kiro" / "skills", False),
    ]

    # Antigravity global plugin bundle
    agy_plugin_root = home / ".gemini" / "config" / "plugins" / PLUGIN_DIR_NAME
    agy_skills_dir = agy_plugin_root / "skills"
    targets.append(
        (
            f"Google Antigravity (~/.gemini/config/plugins/{PLUGIN_DIR_NAME})",
            agy_skills_dir,
            False,
        )
    )

    # KiroCrew (only if KiroCrew is installed on this machine)
    kiro_crew_root = home / ".kiro" / "crew"
    if kiro_crew_root.is_dir():
        targets.append(
            ("KiroCrew (~/.kiro/crew/skills)", kiro_crew_root / "skills", not force_crew)
        )

    if not dry_run:
        agy_plugin_root.mkdir(parents=True, exist_ok=True)
        (agy_plugin_root / "plugin.json").write_text(
            json.dumps(PLUGIN_METADATA, indent=2) + "\n", encoding="utf-8"
        )

    print(f"Installing {len(skills)} skill(s) globally for user: {home}\n")

    for label, target_dir, preserve_existing in targets:
        if not dry_run:
            target_dir.mkdir(parents=True, exist_ok=True)
        installed = 0
        skipped = 0
        for sk in skills:
            dst = target_dir / sk.name
            exists = os.path.lexists(dst)
            if exists and (skip_existing or preserve_existing):
                skipped += 1
                continue
            copy_skill(sk, dst, dry_run=dry_run)
            installed += 1

        prefix = "[DRY-RUN] " if dry_run else "[OK] "
        extra = f" ({skipped} existing preserved)" if skipped else ""
        print(f"  {prefix}{label}: {installed} synced{extra}")

    universal_agents, kiro_agents = discover_repo_agents(repo_root)
    sync_agent_files(
        "Universal Agents (~/.agents/agents)",
        universal_agents,
        home / ".agents" / "agents",
        skip_existing=skip_existing,
        dry_run=dry_run,
    )
    sync_agent_files(
        "Kiro Agents (~/.kiro/agents)",
        kiro_agents,
        home / ".kiro" / "agents",
        skip_existing=skip_existing,
        dry_run=dry_run,
    )


def install_project(
    repo_root: Path,
    skills: list[Path],
    project_dir: Path,
    skip_existing: bool = False,
    dry_run: bool = False,
) -> None:
    project_dir = project_dir.resolve()
    print(f"Installing {len(skills)} skill(s) into project: {project_dir}\n")

    proj_targets = [
        (".agents/skills", project_dir / ".agents" / "skills"),
        (".claude/skills", project_dir / ".claude" / "skills"),
        (".kiro/skills", project_dir / ".kiro" / "skills"),
    ]

    for label, target_dir in proj_targets:
        if target_dir.resolve() == (repo_root / ".agents" / "skills").resolve():
            print(f"  [SKIP] {label}: source directory itself")
            continue
        if not dry_run:
            target_dir.mkdir(parents=True, exist_ok=True)
        count = 0
        for sk in skills:
            dst = target_dir / sk.name
            if os.path.lexists(dst) and skip_existing:
                continue
            copy_skill(sk, dst, dry_run=dry_run)
            count += 1
        prefix = "[DRY-RUN] " if dry_run else "[OK] "
        print(f"  {prefix}{label}: {count} skill(s) synced")

    agents_md = repo_root / "AGENTS.md"
    if agents_md.is_file() and project_dir != repo_root.resolve():
        for doc_rel in ("AGENTS.md", "CLAUDE.md", ".kiro/steering/presentation-skills.md"):
            dst_doc = project_dir / doc_rel
            if dst_doc.exists() and skip_existing:
                continue
            if not dry_run:
                dst_doc.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(agents_md, dst_doc)
            prefix = "[DRY-RUN] " if dry_run else "[OK] "
            print(f"  {prefix}Copied guide -> {doc_rel}")

    if project_dir != repo_root.resolve():
        universal_agents, kiro_agents = discover_repo_agents(repo_root)
        sync_agent_files(
            ".agents/agents",
            universal_agents,
            project_dir / ".agents" / "agents",
            skip_existing=skip_existing,
            dry_run=dry_run,
        )
        sync_agent_files(
            ".kiro/agents",
            kiro_agents,
            project_dir / ".kiro" / "agents",
            skip_existing=skip_existing,
            dry_run=dry_run,
        )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Install AI Agent Skills Arsenal across Antigravity, Claude, Codex/ChatGPT, Kiro, and other AI agents."
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List all available skills in this repository and exit.",
    )
    parser.add_argument(
        "--only",
        type=str,
        default="",
        help="Comma-separated list of skill names to install (default: all).",
    )
    parser.add_argument(
        "--project",
        type=str,
        default="",
        help="Install into a specific project folder instead of global user directories.",
    )
    parser.add_argument(
        "--skip-existing",
        action="store_true",
        help="Do not overwrite skills that already exist in target directories.",
    )
    parser.add_argument(
        "--force-crew",
        action="store_true",
        help="Also overwrite matching skill names inside ~/.kiro/crew/skills.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview actions without modifying any files.",
    )
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent
    skills = discover_repo_skills(repo_root)

    if args.list:
        print(f"Available Skills in Arsenal ({len(skills)}):\n")
        for idx, sk in enumerate(skills, 1):
            _, desc = parse_frontmatter(sk / "SKILL.md")
            short_desc = (desc[:95] + "...") if len(desc) > 98 else desc
            print(f"  {idx:2d}. {sk.name:<28} {short_desc}")
        return

    if args.only:
        wanted = {s.strip() for s in args.only.split(",") if s.strip()}
        skills = [sk for sk in skills if sk.name in wanted]
        missing = wanted - {sk.name for sk in skills}
        if missing:
            print(f"[WARN] Unknown skill name(s): {', '.join(sorted(missing))}")
        if not skills:
            print("[ERROR] No matching skills to install.", file=sys.stderr)
            sys.exit(1)

    if args.project:
        install_project(
            repo_root=repo_root,
            skills=skills,
            project_dir=Path(args.project),
            skip_existing=args.skip_existing,
            dry_run=args.dry_run,
        )
    else:
        install_global(
            repo_root=repo_root,
            skills=skills,
            skip_existing=args.skip_existing,
            force_crew=args.force_crew,
            dry_run=args.dry_run,
        )

    print("\nDone! Restart or open a new session in your AI tool if skills are cached.")


if __name__ == "__main__":
    main()
